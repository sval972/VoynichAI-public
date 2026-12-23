"""Test interrupted shape returns at fixed directed transition counts."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2170 as floor
from tools import E2183 as inherited

SOURCE, VIEWS, HARD_SECONDS = floor.SOURCE, floor.VIEWS, floor.HARD_SECONDS
base, page, encode, markers = floor.base, floor.page, floor.encode, floor.markers
OUT = "results/E2184"
REG = "data/metadata/E2184_registration.json"
PROTOCOL = "experiments/E2184_FIXED_DIRECTED_SHAPE_PAIRS_PROTOCOL.md"
CODE = "tools/E2184.py"
PANELS = ("ALL", "GEOMETRY", "GEOMETRY_WITHIN_LINE")
LIMITS = {"ALL": (1000, 100, 20), "GEOMETRY": (1000, 40, 14),
          "GEOMETRY_WITHIN_LINE": (400, 25, 10)}
MARGIN = Fraction(2, 1000)


def hit(a, b, c):
    return int(a == c and a != b)


def stubs(left, right, pivot):
    """Two labeled slots use all ordered distinct assignments when pools agree."""
    start_counts = Counter(x[2] for x in right)
    end_counts = Counter(x[1] for x in left)
    intersection = set(x[0] for x in left) & set(x[0] for x in right)
    same = sum(item[0] in intersection and hit(item[1], pivot, item[2]) for item in left)
    numerator = sum(n * start_counts[a] for a, n in end_counts.items() if a != pivot) - same
    denominator = len(left) * len(right) - len(intersection)
    return Fraction(numerator, denominator)


def enumerate_stubs(left, right, pivot):
    choices = [hit(a[1], pivot, c[2]) for a, c in product(left, right) if a[0] != c[0]]
    return Fraction(sum(choices), len(choices))


def orbit(nodes, edges, b, positions, preserve, audit):
    """Expected indicators on each interior visit to one middle shape."""
    prefixes = [(i, nodes[hi - 1], nodes[lo + 1])
                for i, (lo, hi) in enumerate(zip(positions, positions[1:]))]
    pools = defaultdict(list)
    keys = [tuple(edges[lo:hi]) if preserve else () for lo, hi in zip(positions, positions[1:])]
    for key, item in zip(keys, prefixes, strict=True):
        pools[key].append(item)
    evaluate = enumerate_stubs if audit else stubs
    for j, position in enumerate(positions):
        if position == 0 or position == len(nodes) - 1:
            continue
        left = pools[keys[j - 1]] if j else ((-1, nodes[position - 1], b),)
        right = pools[keys[j]] if j < len(keys) else ((-2, b, nodes[position + 1]),)
        yield position, evaluate(left, right, b)


def tape_result(rows, audit):
    nodes = [floor.joint.shape(r["word"]) for r in rows]
    edges = [(a["i"], b["i"], a["locus"] == b["locus"]) for a, b in zip(rows, rows[1:])]
    visits = defaultdict(list)
    if audit:
        for b in sorted(set(nodes)):
            visits[b] = [i for i, a in enumerate(nodes) if b == a]
    else:
        for i, b in enumerate(nodes):
            visits[b].append(i)
    results = [{pos: p for b, locations in visits.items()
                for pos, p in orbit(nodes, edges, b, locations, preserve, audit)}
               for preserve in (False, True)]
    expected = set(range(1, len(rows) - 1))
    assert set(results[0]) == set(results[1]) == expected
    evidence = []
    for pos in sorted(expected):
        x, y = (r[pos] for r in results)
        a = hit(*nodes[pos-1:pos+2])
        z = edges[pos-1][-1] and edges[pos][-1]
        assert all(0 <= p <= 1 and (p not in (0, 1) or a == p) for p in (x, y))
        evidence.append([a, z, x.numerator, x.denominator, y.numerator, y.denominator])
    edges_digest = sha256(encode(sorted(Counter(zip(nodes, nodes[1:])).items()))).hexdigest()
    return dict(words=len(rows), rows=evidence, edges_sha256=edges_digest,
                geometry_sha256=sha256(encode(edges)).hexdigest(),
                positions_sha256=sha256(encode([(r["locus"], r["i"]) for r in rows])).hexdigest())


def panels(book, panel, seed, audit):
    index = 2 if panel == "ALL" else 4
    outcomes = {}
    totals = Counter()
    for g, pages in book.items():
        rows = [r for roles in pages.values() for role in roles.values() for r in role["rows"]
                if panel != "GEOMETRY_WITHIN_LINE" or r[1]]
        if not rows:
            continue
        observed = sum(r[0] for r in rows)
        values = [Fraction(r[index], r[index + 1]) for r in rows]
        expected = sum(values)
        informative = sum(0 < x < 1 for x in values)
        totals.update(dict(windows=len(rows), observed=observed, groups=1,
                           informative=informative, informative_groups=int(informative > 0)))
        outcomes[g] = (values, observed, expected)
    gate = tuple(totals[k] for k in ("windows", "informative", "informative_groups"))
    effects = {g: (o - e) / len(p) for g, (p, o, e) in outcomes.items()}
    result = {**dict(totals), "expected": float(sum(v[2] for v in outcomes.values()))}
    result["test"] = (floor.memory.infer(effects, seed, audit, MARGIN)
                      if all(a >= b for a, b in zip(gate, LIMITS[panel], strict=True))
                      else dict(status="UNASSESSABLE"))
    return result


def verdict(views):
    states = [v["panels"]["ALL"]["test"]["status"] for v in views.values()]
    if "UNASSESSABLE" in states:
        return "UNASSESSABLE_PRIMARY"
    if states == ["POSITIVE", "POSITIVE"]:
        return "BOTH_EXCESS_AT_EXACT_DIRECTED_PAIRS"
    if states == ["NEGATIVE", "NEGATIVE"]:
        return "BOTH_DEPLETED_AT_EXACT_DIRECTED_PAIRS"
    if states == ["EQUIVALENT", "EQUIVALENT"]:
        return "BOTH_EQUIVALENT"
    return "OPEN_OR_MIXED"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    assert floor.grouped.prior.whole.prior.prefix.role.__module__ == "tools.E1711"
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    original = floor.grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for i, v in enumerate(VIEWS):
        groups = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
        for r in original[v]:
            groups[r["group"]][r["page"]][r["role"]].append(r)
        book = {}
        for g, pages in sorted(groups.items()):
            book[g] = {p: {k: tape_result(rows, audit) for k, rows in sorted(roles.items())}
                       for p, roles in sorted(pages.items())}
            checkpoint(dict(view=v, group=g, pages=len(pages)))
        results = {p: panels(book, p, 2184000 + 1000 * i + 100 * j, audit)
                   for j, p in enumerate(PANELS)}
        if not owned:
            assert results["ALL"]["windows"] == (4514, 12121)[i]
            assert results["ALL"]["observed"] == (315, 936)[i]
            assert results["GEOMETRY_WITHIN_LINE"]["windows"] == (2368, 6533)[i]
        assert results["ALL"]["observed"] == results["GEOMETRY"]["observed"]
        views[v] = dict(words=len(original[v]), panels=results, ledger=book)
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)

def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        if peak >= 768*1024**2 or time.monotonic()-start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row))
                stream.flush()
                assert stream.tell()<1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path,digest,True)
            result = evaluate(raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise

def exhaustive_expected(nodes, edges, b, positions, preserve):
    intervals = tuple(zip(positions, positions[1:]))
    types = tuple(tuple(edges[lo:hi]) if preserve else () for lo, hi in intervals)
    observed_edges = Counter(zip(nodes, nodes[1:]))
    hits = defaultdict(list)
    for order in permutations(range(len(intervals))):
        if any(types[i] != types[j] for i, j in enumerate(order)):
            continue
        start = positions[0]
        new = list(nodes[:start + 1])
        assigned_positions = [start]
        for i in order:
            lo, hi = intervals[i]
            new.extend(nodes[lo + 1:hi + 1])
            assigned_positions.append(len(new) - 1)
        new.extend(nodes[positions[-1] + 1:])
        assert len(new) == len(nodes)
        assert Counter(zip(new, new[1:])) == observed_edges
        if preserve:
            assert assigned_positions == positions
        for j, pos in enumerate(assigned_positions):
            if 0 < pos < len(nodes) - 1:
                hits[positions[j]].append(hit(*new[pos-1:pos+2]))
    return {pos: Fraction(sum(choices), len(choices)) for pos, choices in hits.items()}


def qualify():
    cases = 0
    for n in range(3, 7):
        for nodes in product(range(3), repeat=n):
            edges = tuple((2+i%3, 2+(i+1)%3, i%3 < 2) for i in range(n-1))
            for v in set(nodes):
                locations = [i for i, x in enumerate(nodes) if x == v]
                for preserve in (False, True):
                    want = exhaustive_expected(nodes, edges, v, locations, preserve)
                    assert want == dict(orbit(nodes, edges, v, locations, preserve, False))
                    assert want == dict(orbit(nodes, edges, v, locations, preserve, True))
                    cases += 1
    return cases


def fixture():
    role_of = floor.grouped.prior.whole.prior.prefix.role
    mapping = dict(zip("abcdefghijklmnopqrstuvwxyz", ("A"+c for c in "123456789abcdefghijklmnopq"), strict=True))
    seen = Counter()
    pattern = ("abdc", "fgklmn") * 5 + ("tousycl", "fgklmn") * 5
    for row, split, folds in inherited.fixture():
        tokens, units, spans = (row[k].copy() for k in ("tokens", "units", "spans"))
        page_id = row["locus_id"].rsplit(".", 1)[0]
        for i in range(1, len(tokens)):
            key = row["source"], page_id, role_of(i, len(tokens))
            w = pattern[seen[key] % len(pattern)]
            seen[key] += 1
            c = [mapping[k] for k in w]
            tokens[i], units[i] = w, c
            spans[i] = [dict(start=j, end=j+1, code=x, rule_line=1) for j, x in enumerate(c)]
        yield row | dict(tokens=tokens, units=units, spans=spans), split, folds


def owned():
    folder = OUT + "/owned/" + str(time.time_ns())
    base.write(folder + "/started.json", dict(source_payload_reads=0, protected_payload_reads=0))
    try:
        cases = qualify()
        p = folder + "/invented.jsonl.gz"
        with gzip.open(ROOT/p, "xb") as stream:
            for row, split, folds in fixture():
                stream.write(encode(row))
        digest = base.sha(p)
        run_once(p, digest, split, folds, folder, False, "0"*40, True)
        floor.verify_producer_receipt(folder, "0"*40, p)
        receipt = run_once(p, digest, split, folds, folder, True, "0"*40, True)
        assert receipt["status"] == "AUDIT_PASS"
        assert receipt["outcome"] == "BOTH_EXCESS_AT_EXACT_DIRECTED_PAIRS"
    except BaseException as error:
        base.write(folder + "/original_owned_failure.json", dict(
            error_type=type(error).__name__, error=str(error),
            source_payload_reads=0, protected_payload_reads=0))
        raise
    base.write(folder + "/qualification.json", dict(status="PASS", source_payload_reads=0,
        protected_payload_reads=0, complete=receipt, exhaustive_orbit_checks=cases,
        planted="Both complete roles with two stretches of more frequent shape recurrence"))
    print(folder + "/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    path,digest=next(iter(SOURCE.items()))
    if audit:
        floor.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
