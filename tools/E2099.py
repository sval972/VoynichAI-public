"""Compare held local-context gains under an exact-width historical intervention."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2083 as intervention, E2096 as memory

base, page, encode = intervention.base, intervention.page, intervention.encode
SOURCE = intervention.SOURCE
ROLE = intervention.sequence.prior.whole.prior.prefix.role
HARD_SECONDS = 220
OUT = "results/E2099"
REG = "data/metadata/E2099_registration.json"
PROTOCOL = "experiments/E2099_HISTORICAL_CONTEXT_INTERVENTION_PROTOCOL.md"
CODE = "tools/E2099.py"
MARGIN = F(1, 50)
START, STOP = "<START>", "<STOP>"
ALPHABET_SIZE = 0x110000 - 0x800 + 1  # Unicode scalars and the terminal symbol.
PANELS = ("ALL", "CONTINUATION", "STOP")


def intake(raw, audit, checkpoint, owned):
    lines = defaultdict(lambda: defaultdict(list))
    census, unassigned = Counter(), Counter()
    seen = set()
    previous = -1
    for i, line in enumerate(raw.splitlines()):
        if i % 1024 == 0:
            checkpoint(dict(stage="SOURCE_ALIGNMENT", records=i))
        row = json.loads(line)
        ident, start = row["record_id"], row["byte_start"]
        assert start > previous and ident not in seen
        previous = start
        seen.add(ident)
        p, l = row["page_event_path"], row["line_event_path"]
        status = row["status"]
        census[status] += 1
        pair = None
        if status == "excluded":
            assert row["reason"]
        else:
            assert status == "accepted" and p and l
            a, b, c = row["facs"], row["dipl"], row["class"]
            census[c] += 1
            assert isinstance(a, str) and isinstance(b, str) and a and b
            if c == "marked_changed":
                assert a != b and intervention.historical.previous_study.calibration.spans_of(row, audit)
                census["width_preserving"] += int(len(a) == len(b))
                census["width_changing"] += int(len(a) != len(b))
            else:
                assert c in ("unchanged", "marked_unchanged") and a == b
            pair = (a, b) if len(a) == len(b) else (a, a)
        if p and l:
            lines[p][l].append((start, ident, pair))
        else:
            unassigned[status] += 1
    assert sum(len(row) for p in lines.values() for row in p.values()) + unassigned.total() == len(seen)
    rosters, inventories = {}, {}
    for p, events in sorted(lines.items()):
        found = []
        counts = Counter()
        order = sorted(events, key=lambda l: events[l][0][0])
        for line in order:
            source = events[line]
            counts["records"] += len(source)
            if any(row[2] is None for row in source):
                counts["has_excluded"] += 1
                continue
            if len(source) < 4:
                counts["short"] += 1
                continue
            counts["admitted_lines"] += 1
            counts["admitted_words"] += len(source)
            for i, (start, ident, pair) in enumerate(source[1:], 1):
                a, b = pair
                assert len(a) == len(b) and not any(0xd800 <= ord(c) <= 0xdfff for c in a+b)
                found.append((start, ident, ROLE(i, len(source)), a, b))
                counts["treated_words"] += int(a != b)
        assert len(found) == counts["admitted_words"] - counts["admitted_lines"]
        counts["scored_words"] = len(found)
        rosters[p] = found
        inventories[p] = dict(lines=len(events), counts=dict(counts))
    if not owned:
        assert {k: census[k] for k in intervention.known.hist.EXPECTED} == intervention.known.hist.EXPECTED
        assert (census["width_preserving"], census["width_changing"]) == (5900, 15375)
        totals = Counter()
        for t in inventories.values():
            totals.update(t["counts"])
        assert sum(r["lines"] for r in inventories.values()) == 3929
        assert (totals["admitted_lines"], totals["admitted_words"], totals["scored_words"],
                totals["treated_words"]) == (1689, 27528, 25839, 2575)
    return rosters, inventories, dict(census), dict(unassigned)


def law(pairs, audit):
    """Positive finite Unicode support, including symbols absent from the fit."""
    target, edges, tri = Counter(), Counter(), Counter()
    predecessor, pair_count = Counter(), Counter()
    for word in pairs:
        tape = (START, *word, STOP)
        target.update(tape[1:])
        if audit:
            for i in range(1, len(tape)):
                a, b = tape[i-1:i+1]
                edges[a,b] += 1
                if i > 1:
                    tri[tape[i-2],a,b] += 1
        else:
            edges.update(zip(tape, tape[1:]))
            tri.update(zip(tape, tape[1:], tape[2:]))
    for (a, _), count in edges.items():
        predecessor[a] += count
    for (a, b, _), count in tri.items():
        pair_count[a,b] += count
    prior_size = target.total() + 1.
    assert prior_size > 1. and target[STOP] > 0

    @lru_cache(maxsize=12000)
    def ratio(a, b, c):
        # The first sign has the same emission in both laws, renormalized
        # to exclude STOP at start. The rest of the rows include STOP.
        background = (target[c] + 1./ALPHABET_SIZE) / prior_size
        short = (edges[b,c] + 20.*background) / (predecessor[b] + 20.)
        long = (tri[a,b,c] + 20.*short) / (pair_count[a,b] + 20.)
        assert 0. < short <= 1. and 0. < long <= 1.
        return log2(long) - log2(short) if audit else log2(long / short)

    @lru_cache(maxsize=12000)
    def score(word):
        tape = (START, *word, STOP)
        terms = [ratio(a, b, c) for a, b, c in zip(tape, tape[1:], tape[2:])]
        stop = terms[-1]
        inner = fsum(terms[:-1])
        return (inner + stop, inner, stop)
    return score, dict(words=target[STOP], observed_symbols=len(target)-1, edge_cells=len(edges), triple_cells=len(tri),
                       normalizer=prior_size)


def fit(rosters, train, audit):
    by_role = defaultdict(Counter)
    selected = set(train)
    for p in sorted(rosters) if audit else train:
        for _, _, role, a, b in rosters[p]:
            by_role[role].update((a,b))
    if audit:
        for p in sorted(rosters.keys() - selected):
            for _, _, role, a, b in rosters[p]:
                by_role[role].subtract((a,b))
        by_role = {r:+c for r,c in by_role.items() if c.total()}
    result = {}
    for role, counts in sorted(by_role.items()):
        result[role] = law((w for w,n in sorted(counts.items()) for _ in range(n)), audit)
    return result

def book_entry(rows, fits, audit):
    proof = sha256()
    treated = []
    seen = 0
    for start, ident, role, a, b in rows:
        proof.update(encode([start, ident, role, len(a), sha256(encode([a,b])).hexdigest()]))
        score = fits[role][0]
        left, right = score(a), score(b)
        if a == b:
            assert left == right
        else:
            seen += 1
            treated.append((left, right))
    assert seen == len(treated)
    if audit:
        before = [fsum(left[j] for left, _ in treated) for j in range(len(PANELS))]
        after = [fsum(right[j] for _, right in treated) for j in range(len(PANELS))]
    else:
        before = [fsum(v) for v in zip(*(a for a,_ in treated))] if treated else [0.]*len(PANELS)
        after = [fsum(v) for v in zip(*(b for _,b in treated))] if treated else [0.]*len(PANELS)
    diff = [fsum(right[j]-left[j] for left, right in treated) for j in range(len(PANELS))]
    assert all(abs(b-a-d) < 1e-9 for a,b,d in zip(before,after,diff,strict=True))
    assert abs(diff[0]-diff[1]-diff[2]) < 1e-9
    return dict(counts=len(rows), treated=seen, unchanged=len(rows)-seen, before=before, after=after, delta=diff,
                proof=proof.hexdigest())


def assess(book, audit):
    cells = {p: row for p,row in book.items() if row["treated"]}
    n = len(cells)
    count = sum(row["treated"] for row in cells.values())
    support = dict(treated_words=count, pages=n, passes=count>=200 and n>=25)
    result = dict(support=support, panels={})
    for j, name in enumerate(PANELS):
        comparisons = {p: row["delta"][j]/row["treated"] for p,row in cells.items()}
        if support["passes"]:
            result["panels"][name] = memory.infer(comparisons, 2099000+j, audit, MARGIN)
        else:
            result["panels"][name] = dict(status="UNASSESSABLE")
        for key in ("before","after"):
            result["panels"][name][key] = fsum(r[key][j]/r["treated"] for r in cells.values())/n if n else None
    result["outcome"] = result["panels"]["ALL"]["status"]
    return result


def evaluate(raw, audit, budget, checkpoint, owned):
    rosters, inventories, census, unassigned = intake(raw, audit, checkpoint, owned)
    eligible = {p for p, rows in rosters.items() if rows}
    page_order = sorted(eligible, key=lambda p:(sha256(encode(p)).hexdigest(), p))
    folds = [page_order[i::5] for i in range(5)]
    assert len(eligible)>=5 and all(folds)
    evidence, book = {}, {}
    for i, held in enumerate(folds):
        targets = set(held)
        train = sorted(eligible-targets)
        assert train and not set(train)&targets
        fits = fit(rosters, train, audit)
        total = sum(len(rosters[p]) for p in train)
        assert sum(m["words"] for _,m in fits.values()) == 2*total
        evidence[str(i)] = dict(train=train, held=sorted(held), train_slots=total,
                                roles={k:m for k,(_,m) in fits.items()})
        checkpoint(dict(stage="FIT_SEALED", fold=i, train_slots=total))
        for p in sorted(held):
            assert p not in book
            row = book_entry(rosters[p], fits, audit)
            assert row["treated"]==inventories[p]["counts"].get("treated_words",0)
            book[p] = row
            checkpoint(dict(stage="PAGE_COMPLETE", page=p, words=row["counts"], treated=row["treated"]))
    assert set(book)==eligible
    budget()
    return assess(book,audit) | dict(fits=evidence, ledger=book, page_inventories=inventories,
                                     census=census, unassigned=unassigned, protected_access=False)


def qualify():
    # A known reversible recoding can change every sign while preserving
    # each score exactly, since the fitted pool has the same symmetry.
    marked = "abc"
    alternate = "xyz"
    for audit in (False, True):
        q,_ = law([marked,alternate]*60, audit)
        assert q(marked)==q(alternate)
        # Two separate previous contexts feed the same current sign.
        # A coherent continuation improves the long-history relative score.
        q,_ = law(["abc","dbe"]*200+["abe","dbc"]*5, audit)
        good, bad = q("abc"),q("abe")
        assert good[0] - bad[0] > .5
        assert good[1] - bad[1] > .5
        assert bad[0] - good[0] < -.5
        assert all(abs(z[0]-z[1]-z[2])<1e-12 for z in (good,bad,q("xλ")))
        # Arbitrary positive renormalizers by width affect scores by an
        # identical amount in each reading and cancel in the paired difference.
        w1, w2, common = F(4, 25), F(8, 75), F(3, 100)
        p1a, p2a, p1b, p2b = F(1, 100), F(1, 150), F(1, 250), F(1, 350)
        adjusted_a=(common*p2a/w2)/(common*p1a/w1)
        adjusted_b=(common*p2b/w2)/(common*p1b/w1)
        assert adjusted_b/adjusted_a == (p2b/p1b)/(p2a/p1a)
def fixture():
    i = 0
    for p in range(124):
        title = f"owned-{p:03d}"
        for l in range(70):
            line = f"line-{l:02d}"
            yield intervention.previous.plain(title,line,i,"primus")
            i += 1
            if l%2==0:
                yield intervention.known.prior.example(title,line,i,["a","z"],[("x","y")])
            else:
                yield intervention.previous.plain(title,line,i,"ayz")
            i += 1
            for word in ("abdus","moran","tractum","stilus"):
                yield intervention.previous.plain(title,line,i,word)
                i += 1
            yield intervention.known.prior.example(title,line,i,["ab","d"],[("c","qe")])
            i += 1
            if l in (3,4):
                yield intervention.previous.plain(title,line,i,"optional") | dict(status="excluded",reason="owned line exclusion")
                i += 1


def verify_producer_receipt(out,freeze,expected):
    receipt=base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"]==freeze and receipt["status"]=="COMPLETE"
    assert receipt["sources_consumed"]==[expected]
    payload=f"{out}/producer.json.gz"
    assert receipt["outputs"]=={payload:base.sha(payload)}
    assert not (ROOT/out/"producer_original_failure.json").exists()


def run_once(path, digest, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E013_PAIRED_ONLY"))
            consumed.append(path)
            raw = intervention.previous.archive.read(path,digest)
            result = evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise




def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        path=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/path,"xb") as f:
            for r in fixture():
                f.write(encode(r))
        digest=base.sha(path)
        run_once(path,digest,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,digest,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        a=base.readgz(out+"/producer.json.gz")
        assert a["support"]["passes"] and a["census"]["excluded"]==248
        assert a["census"]["width_changing"]==124*70
        assert len(a["ledger"])==124
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact recoding and common-width cancellation", "planted positive and negative continuation",
            "full paired archive, untouched wider expansions, preserved gaps, original roles",
            "two independent counts, direct scores and result finalization"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
