"""Compare earlier-short and earlier-long relations at matched line separation."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2034 as previous, E2037 as invented, E2027 as edits
from tools import E2039 as geometry

base, page, encode = previous.base, previous.page, previous.encode
bridge, ref, markers = previous.bridge, previous.ref, previous.markers
SOURCE, VIEWS, MAPS = previous.SOURCE, previous.VIEWS, previous.MAPS
OUT = "results/E2051"
REG = "data/metadata/E2051_registration.json"
PROTOCOL = "experiments/E2051_REPLACEMENT_LINE_DIRECTION_PROTOCOL.md"
CODE = "tools/E2051.py"
HARD_SECONDS = 240
METRICS = ("REPLACE", "INSERT", "REPLACE_MINUS_INSERT")


def relation(short, long, audit):
    assert len(long) == len(short) + 1
    if edits.deletions(short, long, audit):
        return 2
    return int(bool(geometry.indices(short, long, audit)))


def tag(line_a, role_a, width_a, line_b, role_b, width_b, axis):
    assert line_a < line_b and role_a != role_b
    delta = width_b[axis] - width_a[axis]
    if abs(delta) != 1:
        return None
    a = (role_a, *width_a)
    b = (role_b, *width_b)
    gap = line_b - line_a
    return ((gap, *a, *b), 0) if delta > 0 else ((gap, *b, *a), 1)


def line_stocks(target, ranks, widths):
    populations = defaultdict(lambda: defaultdict(Counter))
    for r in target:
        populations[ranks[r.line]][r.cell[1], widths[r.word]][r.word] += 1
    return sorted(populations.items())


def count_part(target, ranks, widths, units, budget, audit):
    tables = [defaultdict(lambda: [[0, 0, 0], [0, 0, 0]]) for _ in MAPS]
    coverage = [[0, 0, 0] for _ in MAPS]

    @lru_cache(maxsize=32768)
    def compatible(axis, a, b, orientation):
        form = units[axis]
        x, y = (b, a) if orientation else (a, b)
        return relation(form[x], form[y], audit)

    total = 0
    if audit:
        for i, (x, y) in enumerate(combinations(sorted(target, key=lambda r:ranks[r.line]), 2)):
            if i % 1024 == 0:
                budget()
            a, b = ranks[x.line], ranks[y.line]
            ra, rb = x.cell[1], y.cell[1]
            if a == b or ra == rb:
                continue
            total += 1
            for axis, table in enumerate(tables):
                key = tag(a, ra, widths[x.word], b, rb, widths[y.word], axis)
                if key is not None:
                    signature, orientation = key
                    label = compatible(axis, x.word, y.word, orientation)
                    row = table[signature][orientation]
                    row[0] += 1
                    if label:
                        row[label] += 1
    else:
        for (i, left), (j, right) in combinations(line_stocks(target, ranks, widths), 2):
            budget()
            for (ra, wa), a in left.items():
                for (rb, wb), b in right.items():
                    if ra == rb:
                        continue
                    n = a.total() * b.total()
                    total += n
                    for axis, table in enumerate(tables):
                        key = tag(i, ra, wa, j, rb, wb, axis)
                        if key is not None:
                            signature, orientation = key
                            row = table[signature][orientation]
                            row[0] += n
                            for w, count in a.items():
                                for v, weight in b.items():
                                    label = compatible(axis, w, v, orientation)
                                    if label:
                                        row[label] += count * weight
    panels = {}
    for axis, (m, table) in enumerate(zip(MAPS, tables, strict=True)):
        matched = []
        for signature, pair in sorted(table.items()):
            for row in pair:
                assert 0 <= sum(row[1:]) <= row[0]
                for j, n in enumerate(row):
                    coverage[axis][j] += n
            if pair[0][0] and pair[1][0]:
                matched.append([list(signature), *pair])
        panels[m] = dict(all_width_eligible=coverage[axis], matched=matched)
    return dict(pairs=total, slots=len(target), panels=panels)


def aggregate(parts, m):
    weighted = [[F(), F()], [F(), F()]]
    outcomes = [[0, 0], [0, 0]]
    opportunities = [0, 0]
    mass = strata = 0
    for part in parts:
        for _, forward, reverse in part["panels"][m]["matched"]:
            w = min(forward[0], reverse[0])
            assert w > 0
            mass += w
            strata += 1
            for o, row in enumerate((forward, reverse)):
                opportunities[o] += row[0]
                for k, hit in enumerate(row[1:]):
                    outcomes[o][k] += hit
                    weighted[o][k] += F(w * hit, row[0])
    return dict(mass=mass, strata=strata, opportunities=opportunities, hits=outcomes,
                weighted=[[str(v) for v in row] for row in weighted])


def assess(ledger, m, audit, seed):
    groups = {}
    all_rows = [0, 0, 0]
    for group, book in ledger.items():
        parts = [p for pg in book.values() for p in pg]
        groups[group] = aggregate(parts, m)
        for p in parts:
            for k, v in enumerate(p["panels"][m]["all_width_eligible"]):
                all_rows[k] += v
    active = {g:r for g,r in groups.items() if r["mass"]}
    mass = sum(r["mass"] for r in active.values())
    matched = [sum(r["opportunities"][i] for r in active.values()) for i in range(2)]
    summed = [[sum(r["hits"][o][k] for r in active.values()) for k in range(2)] for o in range(2)]
    supports = {}
    for k, key in enumerate(METRICS[:2]):
        event_groups = [sum(r["hits"][o][k]>0 for r in active.values()) for o in range(2)]
        supports[key] = dict(passes=len(active)>=20 and mass>=1000 and min(event_groups)>=10
                             and min(row[k] for row in summed)>=50, event_groups=event_groups)
    supports[METRICS[2]] = dict(passes=all(v["passes"] for v in supports.values()))
    contrasts = {}
    rate = [[F(), F()], [F(), F()]]
    effects = {k:{} for k in METRICS}
    for g,r in active.items():
        vals = [[F(x) * 1000 / r["mass"] for x in row] for row in r["weighted"]]
        for i in range(2):
            for j in range(2):
                rate[i][j] += vals[i][j]
        d, e = [vals[0][i] - vals[1][i] for i in range(2)]
        for key,v in zip(METRICS,(d,e,d-e),strict=True):
            effects[key][g] = [v,v]
    for i,k in enumerate(METRICS):
        test = contrasts[k] = supports[k] | dict(status="UNASSESSABLE")
        if test["passes"]:
            effect = previous.roles.statistic(effects[k], seed+i, audit, F(1))
            test.update(effect=effect,status=previous.replacement.decision(effect))
    points = [[float(v/len(active)) for v in row] for row in rate] if active else None
    return dict(groups=groups, fitted_groups=len(active), matched_pairs=matched, matched_hits=summed,
                common_mass=mass, all_width_eligible=all_rows, rates=points, contrasts=contrasts,
                original_pairs=sum(p["pairs"] for b in ledger.values() for pg in b.values() for p in pg))


def outcome(states):
    if all(x == "POSITIVE" for x in states):
        return "SHORTER_EARLIER"
    if all(x == "NEGATIVE" for x in states):
        return "LONGER_EARLIER"
    if all(x == "EQUIVALENT" for x in states):
        return "DIRECTION_EQUIVALENT"
    if "UNASSESSABLE" in states:
        return "UNASSESSABLE"
    return "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for vi, v in enumerate(VIEWS):
        canonical, inverse = {}, {}
        pages = defaultdict(lambda: defaultdict(list))
        offsets = defaultdict(dict)
        for locus, row in sorted(entries[v].items()):
            bridge.remember(zip(row["tokens"], row["units"], strict=True), canonical, inverse)
            g,p = row["group"],row["page"]
            pages[g][p].extend(ref.half.span(locus, row["tokens"]))
            offsets[p][locus] = row["role"]["source_line_start"]
        ranks = {}
        for p, order in offsets.items():
            assert len(order) == len(set(order.values()))
            ranks[p] = {l:i for i,l in enumerate(sorted(order,key=order.get))}
        units = ({w:tuple(w) for w in canonical}, canonical)
        widths = {w:(len(w),len(u)) for w,u in canonical.items()}
        ledger, fits = {}, {}
        for f in sorted({folds[g] for g in pages}):
            fit = ref.hidden.WidthFit([x for g,b in pages.items() if folds[g] != f
                                       for rows in b.values() for x in rows])
            fits[str(f)] = dict(familiar_types=len(fit.familiar),
                                familiar_sha=sha256(encode(sorted(fit.familiar))).hexdigest())
            for g,book in sorted(pages.items()):
                if folds[g] != f:
                    continue
                dest = ledger[g] = {}
                for p, rows in sorted(book.items()):
                    sides = ref.parity.divide(rows, audit) or ()
                    dest[p] = [count_part(previous.replacement.admit(side,fit,False),ranks[p],widths,
                                          units,budget,audit) for side in sides]
                checkpoint(dict(stage="GROUP_COMPLETE", view=v, fold=f, group=g, pages=len(book)))
        panels = {m:assess(ledger,m,audit,2051000+100*vi+10*i) for i,m in enumerate(MAPS)}
        if not owned:
            for i,m in enumerate(MAPS):
                n,p = previous.ANCHORS[vi][i][0], previous.ANCHORS[vi][i][4]
                assert panels[m]["original_pairs"] == n and panels[m]["all_width_eligible"][1] == p
        views[v] = dict(panels=panels, ledger=ledger, fits=fits, order_sha=sha256(encode(ranks)).hexdigest())
    states = [p["contrasts"]["REPLACE"]["status"] for v in views.values() for p in v["panels"].values()]
    return dict(outcome=outcome(states), views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    from itertools import permutations, product

    a,b = ("abc","arc","arc"), ("axyc","zzzz","axyc")
    positions = [(i,j) for i in (0,2,4) for j in (1,3,5) if abs(j-i)==1]
    forward = tag(0, 1, (3,3), 1, 2, (4,4), 0)
    reverse = tag(0, 2, (4,4), 1, 1, (3,3), 0)
    assert forward == ((1,1,3,3,2,4,4),0)
    assert reverse == (forward[0],1)
    mass, trials = [0,0], [0,0]
    for one,two in product(permutations(a), permutations(b)):
        for i,j in positions:
            o = int(i>j)
            mass[o] += int(relation(one[i//2],two[j//2],False)==1)
            trials[o] += 1
    assert [F(m,n) for m,n in zip(mass,trials,strict=True)] == [F(2,3)]*2
    for audit in (False,True):
        assert relation("abc","abxc",audit)==2
        assert relation("abc","axyc",audit)==1
        assert relation("abc","axyd",audit)==0
        assert relation("a","bc",audit)==0
        assert relation("a","ba",audit)==2
    slots = []
    for i,w in enumerate(("abc","axyc","arc","zzzz","arc","axyc")):
        line = ref.half.span(f"owned.{i}",(w,w,w))
        slots.append(list(line)[i % 2])
    ranks = {r.line:i for i,r in enumerate(slots)}
    words = {r.word for r in slots}
    widths = {w:(len(w),len(w)) for w in words}
    units = {w:tuple(w) for w in words}
    actual = count_part(slots,ranks,widths,(units,units),lambda:None,False)
    assert actual == count_part(slots,ranks,widths,(units,units),lambda:None,True)
    assert actual["pairs"] == 9
    assert len(actual["panels"][MAPS[0]]["matched"]) == 2
    assert aggregate([actual],MAPS[0])["mass"] == 3


def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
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
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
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
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in invented.fixture():
                position = int(r["locus_id"].rsplit(".",1)[1])
                f.write(encode(r | dict(source_line_start=position, source_line_end=position)))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(x["all_width_eligible"][1]>=50 and x["common_mass"]>0 for v in result["views"].values()
                   for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact matched chronological-role and width null on exhaustive invented permutations",
                "separate replacement, simple insertion, width filtering and independent line and slot paths",
                "complete normal-path invented archive passes and real receipt"]))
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
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
