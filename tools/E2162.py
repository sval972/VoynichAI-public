"""Compare order of isolated same-shape visits at exact page inventories."""
from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, groupby, permutations, product
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2159 as previous

base, page, encode, markers = previous.base, previous.page, previous.encode, previous.markers
whole, memory = previous.whole, previous.memory
SOURCE, VIEWS, HARD_SECONDS = previous.SOURCE, previous.VIEWS, previous.HARD_SECONDS
OUT = "results/E2162"
REG = "data/metadata/E2162_registration.json"
PROTOCOL = "experiments/E2162_ISOLATED_VISIT_ORDER_PROTOCOL.md"
CODE = "tools/E2162.py"
PANELS = {"ALL": (500, 20, 40, 12), "DISTINCT_LINES": (300, 20, 30, 10)}
METRICS = ("EXACT", "VARIANT")
MARGIN = F(5, 1000)


def shape(word):
    return len(word), *memory.flags(word)


def relation(u, v, audit):
    """The index of a qualifying disjoint metric, or None."""
    assert len(u) == len(v)
    if audit:
        different = sum(a != b for a, b in zip(u, v, strict=True))
        return different if different < 2 else None
    if u == v:
        return 0
    positions = (i for i, (a, b) in enumerate(zip(u, v, strict=True)) if a != b)
    next(positions)
    return 1 if next(positions, None) is None else None


def inventory_pairs(words, audit):
    """Exact ordered-pair numerators among distinct positions."""
    if audit:
        counts = [0, 0]
        for u, v in combinations(words, 2):
            k = relation(u, v, True)
            if k is not None:
                counts[k] += 2
        return counts
    stock = Counter(words)
    exact = sum(n * (n - 1) for n in stock.values())
    variant = sum(2 * stock[u] * stock[v] for u, v in combinations(sorted(stock), 2)
                  if relation(u, v, False) == 1)
    return [exact, variant]


def single_positions(shapes, audit):
    if audit:
        offset = 0
        for key, run in groupby(shapes):
            n = sum(1 for _ in run)
            if n == 1:
                yield offset, key
            offset += n
        assert offset == len(shapes)
        return
    for i, key in enumerate(shapes):
        if (i == 0 or key != shapes[i - 1]) and (i == len(shapes) - 1 or key != shapes[i + 1]):
            yield i, key


def rolling(rows):
    window = deque(maxlen=3)
    for row in rows:
        window.append(row)
        if len(window) == 3:
            yield tuple(window)


def shape_card(key, all_words, slots, audit):
    words = [r["word"] for _, r in slots]
    assert len(slots) <= all_words
    assert all(shape(w) == key for w in words)
    assert all(b - a >= 2 for (a, _), (b, _) in zip(slots, slots[1:]))
    counts = {p: dict(triples=0, variable=[0, 0], edges=[[0, 0, 0], [0, 0, 0]]) for p in PANELS}
    windows = zip(slots, slots[1:], slots[2:]) if audit else rolling(slots)
    for (_, u), (_, v), (_, w) in windows:
        hits = [relation(a["word"], b["word"], audit) for a, b in ((u, v), (v, w), (u, w))]
        different_lines = len({u["locus"], v["locus"], w["locus"]}) == 3
        panels = ("ALL", "DISTINCT_LINES") if different_lines else ("ALL",)
        for p in panels:
            counts[p]["triples"] += 1
            for i in range(len(METRICS)):
                observed = [int(x == i) for x in hits]
                counts[p]["variable"][i] += int(0 < sum(observed) < 3)
                for j, bit in enumerate(observed):
                    counts[p]["edges"][i][j] += bit
    assert counts["ALL"]["triples"] == max(0, len(words) - 2)
    proofs = [tuple(sorted(Counter(words).items())), [i for i, _ in slots]]
    n = len(words)
    return dict(shape=key, words=all_words, singleton=n,
                inventory_sha256=sha256(encode(proofs)).hexdigest(),
                denominator=n * (n - 1), qualifying=inventory_pairs(words, audit), panels=counts)


def count_page(rows, audit):
    tapes = defaultdict(list)
    for row in rows:
        tapes[row["role"]].append(row)
    roles = {}
    for role, tape in sorted(tapes.items()):
        shapes = [shape(row["word"]) for row in tape]
        distinct = Counter(shapes)
        pool = defaultdict(list)
        for i, key in single_positions(shapes, audit):
            pool[key].append((i, tape[i]))
        cells = [shape_card(k, n, pool[k], audit) for k, n in sorted(distinct.items())]
        roles[role] = dict(words=len(tape), shapes=cells)
    source_order = [(r["locus"], r["source_line_start"], r["i"], r["role"],
                     sha256(r["word"].encode("ascii")).hexdigest()) for r in rows]
    return dict(roles=roles, identity_sha256=sha256(encode(source_order)).hexdigest())


def group_panel(pages, panel):
    n = 0
    variables = [0, 0]
    edges = [[0, 0, 0], [0, 0, 0]]
    expected = [F(0), F(0)]
    for page in pages.values():
        for role in page["roles"].values():
            for cell in role["shapes"]:
                row = cell["panels"][panel]
                triples = row["triples"]
                if not triples:
                    continue
                n += triples
                for i in range(len(METRICS)):
                    variables[i] += row["variable"][i]
                    for j in range(3):
                        edges[i][j] += row["edges"][i][j]
                    expected[i] += F(triples * cell["qualifying"][i], cell["denominator"])
    return dict(triples=n, variables=variables, edges=edges, expected=expected)


def assess(ledger, panel, seed, audit):
    groups = {g: group_panel(pages, panel) for g, pages in ledger.items()}
    groups = {g: r for g, r in groups.items() if r["triples"]}
    group_count = len(groups)
    n = sum(r["triples"] for r in groups.values())
    tests = {}
    for i, name in enumerate(METRICS):
        variable = sum(r["variables"][i] for r in groups.values())
        variable_groups = sum(r["variables"][i] > 0 for r in groups.values())
        ready = all(x >= y for x, y in zip((n, group_count, variable, variable_groups), PANELS[panel], strict=True))
        support = dict(triples=n, groups=group_count, variable=variable, variable_groups=variable_groups, passes=ready)
        sums = [sum(r["edges"][i][j] for r in groups.values()) for j in range(3)]
        rates = [fsum(r["edges"][i][j] / r["triples"] for r in groups.values()) / group_count
                 for j in range(3)] if groups else None
        inventory = fsum(r["expected"][i] / r["triples"] for r in groups.values()) / group_count if groups else None
        values = {}
        for g, row in groups.items():
            first, next_pair, outside = row["edges"][i]
            values[g] = F(first + next_pair - 2 * outside, 2 * row["triples"])
        tests[name] = dict(support=support, counts=sums, rates=rates, inventory=inventory,
                           test=memory.infer(values, seed + i, audit, MARGIN) if ready
                           else dict(status="UNASSESSABLE"))
    return tests


def verdict(views):
    primary = [v["panels"]["ALL"] for v in views.values()]
    exact = [p["EXACT"]["test"]["status"] for p in primary]
    variant = [p["VARIANT"]["test"]["status"] for p in primary]
    if "UNASSESSABLE" in exact:
        return "UNASSESSABLE_EXACT"
    if all(x == "POSITIVE" for x in exact):
        if all(x == "POSITIVE" for x in variant):
            return "EXACT_AND_VARIANT_EXCESS"
        if all(x in ("NEGATIVE", "EQUIVALENT") for x in variant):
            return "EXACT_EXCESS_VARIANT_DIRECTION_COMPATIBLE"
        return "EXACT_EXCESS_VARIANT_UNRESOLVED"
    if all(x == "EQUIVALENT" for x in exact + variant):
        return "PRACTICALLY_EQUIVALENT"
    if all(x == "NEGATIVE" for x in exact):
        return "EXACT_DISFAVORS_SERIAL_RETENTION"
    return "OPEN_OR_MIXED"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for i, witness in enumerate(VIEWS):
        rows = whole.project(entries[witness], audit, budget)
        assert len(rows) == (5000, 12676)[i]
        groups = defaultdict(lambda: defaultdict(list))
        for row in rows:
            groups[row["group"]][row["page"]].append(row)
        ledger = {}
        for g, pages in sorted(groups.items()):
            ledger[g] = {p: count_page(tape, audit) for p, tape in sorted(pages.items())}
            checkpoint(dict(stage="GROUP_COMPLETE", view=witness, group=g, pages=len(pages)))
        before = sum(max(0, role["words"] - 3) for g in ledger.values()
                     for p in g.values() for role in p["roles"].values())
        if not owned:
            assert before == (4310, 11868)[i]
        panels = {p: assess(ledger, p, 2162000 + 1000 * i + 100 * j, audit)
                  for j, p in enumerate(PANELS)}
        views[witness] = dict(words=len(rows), four_position_windows=before, ledger=ledger, panels=panels)
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    roster = ("abc", "abd", "axz", "abc")
    numerators = inventory_pairs(roster, False)
    assert numerators == inventory_pairs(roster, True) == [2, 4]
    all_assignments = list(permutations(roster))
    for i, j in combinations(range(len(roster)), 2):
        n = [sum(relation(t[i], t[j], False) == k for t in all_assignments) for k in range(2)]
        assert [F(x, len(all_assignments)) for x in n] == [F(x, 12) for x in numerators]

    stock = ("abc", "abd", "axz")
    q = (F(2, 7), F(4, 7), F(1, 7))
    for r, s in product((F(0), F(1, 4), F(2, 3)), repeat=2):
        def kernel(c, i, j):
            return c * int(i == j) + (1 - c) * q[j]
        for i, j in product(range(3), repeat=2):
            assert sum(kernel(r, i, k) * kernel(s, k, j) for k in range(3)) == kernel(r * s, i, j)
        for metric in range(2):
            levels = []
            for c in (r, s, r * s):
                levels.append(sum(q[i] * kernel(c, i, j) for i, j in product(range(3), repeat=2)
                                  if relation(stock[i], stock[j], True) == metric))
            near, far = (levels[0] + levels[1]) / 2, levels[2]
            assert near >= far if metric == 0 else near <= far
            if r or s:
                assert near > far if metric == 0 else near < far

    words = ("abc", "abd", "zz", "axz", "zzzq", "abc", "zz", "z", "abd")
    a = list(single_positions([shape(w) for w in words], False))
    b = list(single_positions([shape(w) for w in words], True))
    assert a == b and [i for i, k in a if k == shape("abc")] == [3, 5, 8]
    assert not assess({}, "ALL", 2162000, True)["EXACT"]["support"]["passes"]


def owned_records():
    forms={"ZL":("abc","zz","abc","zz","abd","zz","abd","zz"),"IT":("abc","zz","abd","zz")}
    literal=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    progress=Counter()
    for row,split,folds in whole.fixture():
        tokens,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        p=row["locus_id"].rsplit(".",1)[0]
        tape=forms[row["source"]]
        for i in range(1,len(tokens)):
            role=whole.prior.prefix.role(i,len(tokens))
            key=row["view"],p,role
            w=tape[progress[key]%len(tape)]
            progress[key]+=1
            tokens[i]=w
            units[i]=[literal[c] for c in w]
            spans[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
        yield row | dict(tokens=tokens,units=units,spans=spans),split,folds


def verify_producer_receipt(out, freeze, expected_path):
    previous.verify_producer_receipt(out, freeze, expected_path)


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
        assert len(encode(result)) < 8 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        expected = [("POSITIVE", "NEGATIVE"), ("NEGATIVE", "POSITIVE")]
        for witness, direction in zip(VIEWS, expected, strict=True):
            z = result["views"][witness]["panels"]["ALL"]
            assert tuple(z[k]["test"]["status"] for k in METRICS) == direction
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact finite inventory permutation and ordered pair counts",
                     "exact copy products and opposite near effects for exact and distinct relations",
                     "independent singleton shape and pair enumeration", "both full strict invented phases with both planted directions"]))
    print(out + "/qualification.json")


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
        verify_producer_receipt(OUT, freeze, next(iter(SOURCE)))
    result = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
