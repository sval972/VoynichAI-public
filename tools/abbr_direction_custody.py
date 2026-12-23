"""Build an independently keyed historical abbreviation challenge. No metric or grade.

Run from repository root: python -m tools.abbr_direction_custody
Retain the first private random seed. Re-running with it must write identical bytes.
"""
import difflib
import hashlib
import hmac
import json
import random
import re
import secrets
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from tools.fontenay_opportunities import clean_xml
from tools.fr24432_words import EXCLUDE, SOURCE as FRENCH, UNCERTAIN, XMLID

BASE = Path("results/feasibility/abbr_direction")
BLIND = Path("tmp/abbr_direction_blind")
PRIVATE = Path("tmp/abbr_direction_custody")
LATIN = Path("literature/sources/fontenay/Fontenay-w.xml")
SOURCES = {
    "Fontenay": (LATIN, "f0a882f78b149c6f099d67061acc87dee77f29790d2ee9393bd0755ec467038e"),
    "BnF24432": (FRENCH, "7bb04ca2f28394fe603540e1e00e8972968867706dd4d498c9fe41f0b4e49e44"),
}
LIMIT = 20000
OUTSIDE = {"hi", "ex"}
NAMES = {"persName", "orgName", "placeName", "roleName", "date", "surname", "name",
         "addName", "geogName", "foreign", "num", "soCalled", "q"}
BAD = object()
END = object()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(obj):
    return (json.dumps(obj, ensure_ascii=True, separators=(",", ":")) + "\n").encode()


def immutable(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != raw:
            raise RuntimeError(f"prior bytes differ: {path}")
        return
    with path.open("xb") as f:
        f.write(raw)


def strip_format(text):
    if text is None or not text.strip():
        return ""
    return text.strip() if "\n" in text else text


def span_text(el):
    if any(c.tag not in OUTSIDE for c in el.iter() if c is not el):
        return None
    return "".join(strip_format(t) for t in el.itertext())


def choice(el):
    if sorted(c.tag for c in el) != ["abbr", "expan"]:
        return None
    a, b = (span_text(el.find(k)) for k in ("abbr", "expan"))
    if not a or not b or any(c.isspace() for c in a+b):
        return None
    return (a, b)


def fontenay_part(w):
    parts = []

    def visit(e):
        if e.tag == "choice":
            p = choice(e)
            if p is None:
                raise ValueError
            parts.append(p)
            return
        if e.tag not in {"w", "hi"}:
            raise ValueError
        for text, child in [(e.text, None)] + [(c.tail, c) for c in e]:
            if child is not None:
                visit(child)
            text = strip_format(text)
            if any(c.isspace() or unicodedata.category(c)[0] in "PZ" for c in text):
                raise ValueError
            if text:
                parts.append((text, text))

    try:
        visit(w)
    except ValueError:
        return None
    return parts or None


def fontenay():
    docs = defaultdict(list)
    counts = Counter()
    rosters = defaultdict(list)
    for te in clean_xml(LATIN).iter("TEI"):
        body = te.find("text/body")
        if body is None:
            continue
        name = body.find(".//pb").get("facs")
        # All pieces in the same holding dossier travel together. Only the body
        # of the physical original, never the apparatus or cartulary, is read.
        family = name.rsplit("_", 1)[0]
        rosters[family].append(name)
        run = []

        def flush():
            if run:
                docs[family].append(run[:])
                run.clear()

        def walk(e):
            if e.tag == "w":
                parts = fontenay_part(e)
                if parts:
                    run.append(parts)
                else:
                    flush()
                    counts["excluded_word"] += 1
                return
            if e.tag in NAMES or e.tag in {"body", "div1", "p"}:
                boundary = e.tag in {"p", "div1"}
                if boundary or (e.text or "").strip():
                    flush()
                for c in e:
                    walk(c)
                    if (c.tail or "").strip():
                        flush()
                if boundary:
                    flush()
                return
            # Punctuation, physical boundaries, variant witnesses and any
            # unsupported intervention split runs. No descendants are joined.
            flush()
            counts["barrier_" + e.tag] += 1

        walk(body)
        flush()
    return docs, rosters, counts


def french_unit(unit):
    """Whole paired word pieces, with punctuation and physical divisions as barriers."""
    entries = []
    token = []
    reject = False
    drop_next = False

    def finish():
        nonlocal reject, drop_next
        if token or reject:
            entries.append(None if reject or drop_next else token[:])
            drop_next = False
            token.clear()
            reject = False

    def boundary(divided=False):
        nonlocal drop_next
        finish()
        if divided:
            # Only the immediately preceding token can contribute a divided run.
            if entries and entries[-1] is not None:
                entries[-1] = None
            drop_next = True
        entries.append(None)

    def literal(text):
        if not text:
            return
        for m in re.finditer(r"\s+|[^\s]+", text):
            val = m[0]
            if val.isspace():
                finish()
            else:
                token.append((val, val))

    def visit(e):
        nonlocal reject
        if e.tag == "choice":
            p = choice(e)
            if p is not None:
                token.append(p)
            elif tuple(c.tag for c in e) == ("orig", "reg"):
                visit(e[0])
            else:
                reject = True
                if any(c.tag in {"lb", "pb", "cb"} for c in e.iter()):
                    boundary()
                    reject = True
            return
        if e.tag in {"lb", "pb", "cb", "gb", "handShift"}:
            boundary(e.get("break") == "no")
            return
        if e.tag not in {"p", "l", "orig", "hi", "seg", "ref", "bibl"} | NAMES:
            reject = True
            boundary()
            reject = True
            return
        literal(e.text)
        for c in e:
            visit(c)
            literal(c.tail)
    visit(unit)
    finish()

    def ordinary(c):
        return unicodedata.category(c).startswith(("L", "M", "N"))

    # Ordinary punctuation outside marked spans is a boundary; stripped outer
    # punctuation keeps the adjacent complete word, internal punctuation drops
    # the whole whitespace token. Abbreviation signs inside tagged pairs survive.
    result = []
    for parts in entries:
        if not parts:
            result.append(None)
            continue
        atoms = []
        for a, b in parts:
            if a != b:
                atoms.append((a,b))
            else:
                atoms.extend((c,c) for c in a)
        ok = [a != b or ordinary(a) for a,b in atoms]
        if not any(ok):
            result.append(None)
            continue
        first = ok.index(True)
        last = len(ok) - ok[::-1].index(True)
        if not all(ok[first:last]):
            result.append(None)
            continue
        if first:
            result.append(None)
        result.append(atoms[first:last])
        if last < len(ok):
            result.append(None)
    return result


def french():
    docs = defaultdict(list)
    counts = Counter()
    rosters = defaultdict(list)

    def visit(e, family=None):
        if e.tag == "div":
            if e.get("type") in EXCLUDE:
                return
            if e.get("type") == "text":
                work = e.get(XMLID)
                family = re.sub(r"[0-9]+$", "", work)
                if family in {"Patrenostre", "Patenostres"}:
                    family = "PaterNoster"
                rosters[family].append(work)
        if e.tag in UNCERTAIN:
            return
        if family and e.tag in {"p", "l"}:
            run = []
            for parts in french_unit(e) + [None]:
                if parts:
                    run.append(parts)
                else:
                    counts["barrier_events"] += 1
                    if run:
                        docs[family].append(run)
                        run = []
            return
        for c in e:
            visit(c, family)

    visit(clean_xml(FRENCH).find(".//body"))
    return docs, rosters, counts


def form(parts, i):
    return "".join(chunk[i] for chunk in parts)


def sample(docs):
    # Fixed, outcome-independent order over families. For each family take all
    # original complete runs, stopping at the first one beyond the token budget.
    groups = sorted(docs, key=lambda g: digest(("paired-direction-family-v1|"+g).encode()))
    n = 0
    chosen = []
    for g in groups:
        for run in docs[g]:
            if n + len(run) > LIMIT:
                return chosen
            chosen.append((g, run))
            n += len(run)
    return chosen


def fake_word(parts, letters, rnd, stats):
    """Replace only the same local edit coordinates, preserving true edit sizes."""
    result = []
    for a, b in parts:
        if a == b:
            result.append(b)
            continue
        ops = difflib.SequenceMatcher(None, b, a, autojunk=False).get_opcodes()
        for op, i, j, k, l in ops:
            if op == "equal":
                result.append(b[i:j])
                continue
            stats["edit_"+op] += 1
            new = []
            for z in range(l-k):
                blocked = {a[k+z]}
                if i+z < j:
                    blocked.add(b[i+z])
                candidates = [c for c in letters if c not in blocked]
                if not candidates:
                    raise ValueError("sham replacement alphabet exhausted")
                new.append(rnd.choice(candidates))
            result.extend(new)
    out = "".join(result)
    dip, exp = form(parts,0),form(parts,1)
    assert len(out) == len(dip)
    if dip != exp:
        stats["changed_target"] += 1
        stats["sham_equals_diplomatic"] += out == dip
        stats["sham_equals_expanded"] += out == exp
    return out


def main():
    private_seed = PRIVATE/"seed.bin"
    if not private_seed.exists():
        immutable(private_seed,secrets.token_bytes(32))
    secret = private_seed.read_bytes()
    assert len(secret)==32

    def code(*items):
        return hmac.new(secret,dump(items),"sha256").hexdigest()

    key = {}
    blind = {}
    details = {}
    for coll, extractor in [("Fontenay",fontenay),("BnF24432",french)]:
        path, expected = SOURCES[coll]
        assert digest(path.read_bytes()) == expected
        docs, roster, parse_counts = extractor()
        runs = sample(docs)
        letters = sorted({c for _,r in runs for p in r for c in form(p,1)
                          if unicodedata.category(c).startswith("L")})
        rgen = random.Random(int(code("sham",coll),16))
        fam_tokens = Counter()
        stats = Counter()
        data = []
        for g,r in runs:
            fam_tokens[g] += len(r)
            data.append((g,[(form(p,0),form(p,1),fake_word(p,letters,rgen,stats)) for p in r]))
        details[coll] = dict(source_sha256=expected, source_groups=len(docs),
                             source_tokens=sum(len(r) for rs in docs.values() for r in rs),
                             selected_family_documents={g:roster[g] for g in fam_tokens},
                             family_tokens=fam_tokens, runs=len(runs), multiword_runs=sum(len(r)>1 for _,r in runs),
                             edges=sum(len(r)-1 for _,r in runs), collected_tokens=sum(fam_tokens.values()),
                             exclusions=parse_counts,sham=stats)
        for kind, pair in (("true",[0,1]),("unchanged",[1,1]),("sham",[2,1])):
            ident = code("offer",coll,kind)[:24]
            rnd = random.Random(int(code("encode",ident),16))
            if rnd.randrange(2):
                pair.reverse()
            symbols = sorted({c for _,r in data for w in r for i in pair for c in w[i]})
            handles = rnd.sample(range(1,65536),len(symbols))
            mapping = dict(zip(symbols,handles))
            sides = []
            groups = {g:code("group",ident,g)[:20] for g in fam_tokens}
            for i in pair:
                sides.append({"runs":[{"group":groups[g],"words":[[mapping[c] for c in w[i]] for w in r]}
                                      for g,r in data]})
            raw = dump({"id":ident,"sides":sides})
            blind[ident] = raw
            key[ident] = dict(collection=coll, kind=kind,
                              expanded_side=pair.index(1) if kind!="unchanged" else None,
                              groups=groups,sha256=digest(raw))
    key_raw = dump({"schema":1,"offers":key,"support":details})
    immutable(PRIVATE/"key.json",key_raw)
    immutable(BASE/"custody_commitment.json", dump(dict(key_sha256=digest(key_raw),
              preparer_sha256=digest(Path(__file__).read_bytes()), offers={k:digest(v) for k,v in sorted(blind.items())})))
    for name, raw in sorted(blind.items()):
        immutable(BLIND/(name+".json"),raw)


if __name__ == "__main__":
    main()
