"""External TRAIN admission and discovery-only seed ambiguity. Outputs contain counts only."""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import hashlib
import hmac
import json
import math
import re
import secrets
import unicodedata
import xml.etree.ElementTree as ET

CACHE = Path("literature/raw/PROIEL_SEED_CONTROL")
GOTHIC_TRAIN = Path("results/preparation/20261123_gothic_dictionary/train2/body.bin")
ADDRESS = re.compile(r"(.+) (\d+)\.(\d+)$")


def normalized(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.casefold()) if unicodedata.category(c) != "Mn")


def verify():
    for name, entry in json.loads((CACHE / "receipts.json").read_bytes())["files"].items():
        assert hashlib.sha256((CACHE / name).read_bytes()).hexdigest() == entry["sha256"]
    assert hashlib.sha256(GOTHIC_TRAIN.read_bytes()).hexdigest() == "328b605afa4d7f962e5840eb820723ce661b24ded68dfee482d590defe850639"


def read_source(name, train_file, key):
    ids = set(re.findall(rb"^# sent_id = (\d+)\s*$", train_file.read_bytes(), re.M))
    root = ET.parse(CACHE / (name + "-nt.xml"))
    rows = defaultdict(list)
    blocked = set()
    occurrences = Counter()
    used_ids = set()
    for sent in root.iter("sentence"):
        allowed = sent.get("id").encode() in ids
        if allowed:
            used_ids.add(sent.get("id"))
        for t in sent.iter("token"):
            if not t.get("form") or t.get("part-of-speech") == "u-":
                continue
            m = ADDRESS.fullmatch(t.get("citation-part", ""))
            if not m:
                occurrences["unaddressed"] += int(allowed)
                continue
            address = (m[1], int(m[2]), int(m[3]))
            if not allowed:
                blocked.add(address)
                continue
            form = unicodedata.normalize("NFC", t.get("form"))
            opaque = hmac.digest(key, (name + "|" + form).encode(), "sha256").hex()
            lemma = normalized(t.get("lemma", "")) if t.get("part-of-speech") == "Ne" else ""
            rows[address].append((opaque, lemma, t.get("id"), t.get("alignment-id")))
    for a in blocked:
        rows.pop(a, None)
    geometry = {tag: [len(nodes), sum("alignment-id" in x.attrib for x in nodes)]
                for tag in ("source", "div", "sentence", "token") if (nodes := list(root.iter(tag)))}
    return rows, dict(train_ids=len(ids), nt_train_ids=len(used_ids), edition_fields=geometry,
                      admitted_verses=len(rows), unaddressed=occurrences["unaddressed"])


def dictionary():
    root = ET.parse(CACHE / "dictionary.xml")
    for e in root.iter():
        e.tag = e.tag.split("}")[-1]
    names = defaultdict(set)
    tally = Counter()
    for e in root.iter("entry"):
        tally["entries"] += 1
        form = (e.findtext("form") or "").strip()
        senses = [("".join(t.itertext())).strip() for t in e.findall("sense/tr")
                  if t.get("{http://www.w3.org/XML/1998/namespace}lang") == "grc"]
        if not senses:
            continue
        tally["direct_greek_entries"] += 1
        grammars = [g.get("dbpos") for g in e.findall("grammar")]
        if e.get("type") or "1" not in grammars or not form.isalpha() or not form[0].isupper():
            continue
        admitted = False
        for s in senses:
            clean = unicodedata.normalize("NFC", s)
            if clean.isalpha() and clean[0].isupper():
                names[normalized(form)].add(normalized(clean))
                admitted = True
        tally["admitted_entries"] += int(admitted)
    tally["distinct_headwords"] = len(names)
    tally["multiple_equivalents"] = sum(len(v) > 1 for v in names.values())
    tally["distinct_pairs"] = sum(map(len, names.values()))
    return names, tally


def rank(label, addr):
    s = addr[0] + " " + ".".join(map(str, addr[1:]))
    return hashlib.sha256((label + "|" + s).encode()).digest()


def chapter_split(common):
    books = defaultdict(set)
    for b, ch, v in common:
        books[b].add((b, ch))
    return {c: ("dev" if i % 2 == 0 else "reserve") for cs in books.values()
            for i, c in enumerate(sorted(cs, key=lambda c: rank("chapter", c)))}


def matcher(left_bags, right_bags, pool):
    """Only opaque word multisets and the same anonymous target offer set are visible."""
    def signatures(bags):
        sig = Counter()
        for i, bag in enumerate(bags):
            for word in set(bag):
                sig[word] |= 1 << i
        return sig
    src = signatures(left_bags)
    dst = signatures(right_bags)
    counts = Counter(dst[w] for w in pool)
    return Counter(counts[s] for s in src.values())


def derangement(features):
    n = len(features)

    @lru_cache(None)
    def best(used):
        i = used.bit_count()
        if i == n:
            return (0, ())
        options = []
        for j in range(n):
            if i == j or used & (1 << j):
                continue
            tail = best(used | (1 << j))
            if tail:
                cost = sum(abs(a-b) for a,b in zip(features[i],features[j]))
                options.append((cost + tail[0], (j,) + tail[1]))
        return min(options, default=None)
    return best(0)[1]


def summarize(hist):
    total = sum(hist.values())
    return dict(queries=total, zero=hist[0], unique=hist[1], multiple=total-hist[0]-hist[1],
                sum_candidate_counts=sum(n*count for n,count in hist.items()))


def main():
    verify()
    key = secrets.token_bytes(32)
    gr, gs = read_source("greek", CACHE / "greek-train.conllu", key)
    go, ts = read_source("gothic", GOTHIC_TRAIN, key)
    common = sorted(gr.keys() & go.keys())
    splits = chapter_split(common)
    chapters = defaultdict(list)
    for a in common:
        chapters[a[:2]].append(a)
    freq = Counter(r[0] for a in common if splits[a[:2]] == "dev" for r in go[a])
    def features(a):
        return (len(go[a]), round(sum(math.log2(max(1, freq[r[0]])) for r in go[a])/len(go[a])))

    seeds = defaultdict(Counter)
    seed_chapters = 0
    eligible = Counter()
    support = defaultdict(Counter)
    ref = {r[2]:a for a in common for r in gr[a]}
    links = Counter()
    aligned_targets = Counter()
    name_map, dict_stats = dictionary()
    pairs_by_side = defaultdict(set)
    observed_surfaces = defaultdict(lambda:defaultdict(set))
    form_chapters = defaultdict(lambda:defaultdict(set))
    for a in common:
        part = splits[a[:2]]
        support[a[0]][part+"_verses"] += 1
        terms = []
        for side, data in enumerate((go,gr)):
            terms.append({r[1] for r in data[a] if r[1]})
            for form,lemma,_,_ in data[a]:
                form_chapters[side][form].add(a[:2])
                if lemma:
                    observed_surfaces[side][lemma].add(form)
        for g in terms[0] & name_map.keys():
            for t in terms[1] & name_map[g]:
                pairs_by_side[part].add((g,t))
                eligible[part+"_name_verse_pairs"] += 1
        for _,_,_,tgt in go[a]:
            if not tgt:
                links["gothic_without_link"] += 1
            elif tgt not in ref:
                links["target_outside_common_lexical_frame"] += 1
            elif ref[tgt] != a:
                links["target_in_other_common_verse"] += 1
            else:
                links["within_verse"] += 1
                aligned_targets[tgt] += 1
    links["greek_without_within_verse_link"] = len(ref)-len(aligned_targets)
    links["greek_with_multiple_within_verse_links"] = sum(n>1 for n in aligned_targets.values())
    # Custodian-only admission. Count opportunities; never compare candidates to predictions here.
    reserve_names = defaultdict(set)
    for a in common:
        if splits[a[:2]] != "reserve":
            continue
        for gform, glemma, _, _ in go[a]:
            for tform, tlemma, _, _ in gr[a]:
                if tlemma and tlemma in name_map.get(glemma, ()):
                    reserve_names[a[0]].add((glemma,tlemma,gform,tform))
    name_opportunity = {k: Counter() for k in (2,4,8)}
    usable_names = defaultdict(set)
    for c, addresses in chapters.items():
        part = splits[c]
        support[c[0]][part+"_chapters"] += 1
        if part == "reserve":
            # A lower bound by construction: one distinct five-address panel per chapter.
            # This counts geometry only and emits no selected addresses or lexical answers.
            ordered = sorted(addresses, key=lambda a: rank("reserve-geometry", a))
            props = [features(a) for a in ordered]
            available = any(sum(abs(n-m)<=2 and abs(f-g)<=1 for m,g in props)>=5 for n,f in props)
            support[c[0]]["disjoint_same_chapter_panels"] += int(available)
        if part != "dev" or len(addresses)<8:
            continue
        seed_chapters += 1
        eight = sorted(addresses,key=lambda a:rank("verse",a))[:8]
        pool = {r[0] for a in eight for r in go[a]}
        for k in (2,4,8):
            selected = eight[:k]
            x = [sorted(r[0] for r in gr[a]) for a in selected]
            y = [sorted(r[0] for r in go[a]) for a in selected]
            # A name that never appears at the source in a seed cannot have a nonempty signature.
            # For exact surface prediction the target must also be in the eight-verse candidate pool.
            x_seen = set().union(*map(set,x))
            y_seen = set().union(*map(set,y))
            eligible_records = [r for r in reserve_names[c[0]] if r[3] in x_seen]
            nstats = name_opportunity[k]
            nstats["reserve_form_pair_offers_with_seed_query"] += len(eligible_records)
            for g,t,gform,tform in eligible_records:
                if gform not in pool:
                    nstats["target_absent_from_eight"] += 1
                elif gform in y_seen:
                    nstats["both_surfaces_seen_in_nested_seed"] += 1
                    usable_names[k].add((g,t))
                else:
                    nstats["in_eight_only"] += 1
            wrong = derangement(tuple(map(features, selected)))
            seeds[str(k)+"_paired"].update(matcher(x,y,pool))
            seeds[str(k)+"_wrong"].update(matcher(x,[y[j] for j in wrong],pool))
    for b in support:
        addresses = [a for a in common if a[0]==b and splits[a[:2]]=="reserve"]
        feats = [features(a) for a in addresses]
        for n,f in feats:
            alternatives = sum(abs(n-m)<=2 and abs(f-g)<=1 for m,g in feats)-1
            support[b]["reserve_with_four_decoys"] += int(alternatives>=4)
    pairs = {(g,t) for g, targets in name_map.items() for t in targets}
    for g,t in pairs:
        sides = (g in observed_surfaces[0], t in observed_surfaces[1])
        eligible["dictionary_pair_sides_"+"".join(str(int(v)) for v in sides)] += 1
        if all(sides):
            eligible["multiple_written_forms_either_side"] += int(len(observed_surfaces[0][g])>1 or len(observed_surfaces[1][t])>1)
    for part in ("dev","reserve"):
        eligible[part+"_distinct_colocated_name_pairs"] = len(pairs_by_side[part])
    eligible["colocated_in_both_partitions"] = len(pairs_by_side["dev"] & pairs_by_side["reserve"])
    eligible["reserve_only_colocated"] = len(pairs_by_side["reserve"]-pairs_by_side["dev"])
    eligible["colocated_in_neither"] = len(pairs-(pairs_by_side["dev"]|pairs_by_side["reserve"]))
    for k in (2,4,8):
        name_opportunity[k]["distinct_name_pairs_with_both_surfaces"] = len(usable_names[k])
    return dict(name_opportunity=name_opportunity,greek=gs,gothic=ts, common_verses=len(common), chapters=len(chapters), books=len(support),
                by_book=support, links=links, dictionary=dict_stats, names=eligible,
                recurrent_distinct_types_gothic_greek=[sum(len(v)>1 for v in form_chapters[s].values()) for s in (0,1)],
                development_eight_seed_chapters=seed_chapters, seeds={k:summarize(v) for k,v in seeds.items()})


if __name__ == "__main__":
    out=main()
    Path("results/exploratory/20261202_proiel_seed_feasibility.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
