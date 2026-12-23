"""Match exact two-by-two shape composition before comparing placement."""
from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2086 as spelling

base, page, encode, markers = spelling.base, spelling.page, spelling.encode, spelling.markers
whole, reference = spelling.prior.whole, spelling.reference
SOURCE, VIEWS = spelling.SOURCE, spelling.VIEWS
OUT = "results/E2094"
REG = "data/metadata/E2094_registration.json"
PROTOCOL = "experiments/E2094_FOUR_SHAPE_PLACEMENTS_PROTOCOL.md"
CODE = "tools/E2094.py"
HARD_SECONDS = 240
PANELS = ("JOINT", "WIDTH", "BOTH_WIDTHS", "EXACT")
CLASSES = ("CLUSTERED", "ENCLOSING", "ALTERNATING")
OTHER = {(4,):"ALL_SAME", (1, 3):"THREE_ONE", (1, 1, 2):"TWO_ONE_ONE", (1, 1, 1, 1):"ALL_DISTINCT"}
TESTS = {"CLUMP":(1, 0, -1), "CURVE":(1, -2, 1)}
MARGIN = F(2, 1000)


def features(word, grouped_width):
    n = len(word)
    shape = (n, word.startswith("q"), word.endswith("y"))
    return shape, n, (grouped_width, *shape), word


def pattern(window, audit):
    a, b, c, d = window
    if audit:
        occupancy = tuple(sorted(Counter(window).values()))
        if occupancy != (2, 2):
            return OTHER[occupancy]
        j, = [k for k in range(1, 4) if window[k] == a]
        return ("CLUSTERED", "ALTERNATING", "ENCLOSING")[j - 1]
    if a == b and c == d and a != c:
        return "CLUSTERED"
    if a == d and b == c and a != b:
        return "ENCLOSING"
    if a == c and b == d and a != b:
        return "ALTERNATING"
    sizes = {x: sum(t == x for t in window) for x in window}
    return OTHER[tuple(sorted(sizes.values()))]


def page_inputs(rows, audit):
    roles = defaultdict(list)
    for row in rows:
        roles[row["role"]].append(row["features"])
    output = {}
    for role, tape in sorted(roles.items()):
        n = max(0, len(tape) - 3)
        if audit:
            iterator = (tape[i - 3:i + 1] for i in range(3, len(tape)))
        else:
            def roll():
                history = deque(maxlen=4)
                for x in tape:
                    history.append(x)
                    if len(history) == 4:
                        yield tuple(history)
            iterator = roll()
        counts = [Counter() for _ in PANELS]
        for columns in iterator:
            for i, window in enumerate(zip(*columns, strict=True)):
                counts[i][pattern(window, audit)] += 1
        assert all(c.total() == n for c in counts)
        output[role] = dict(words=len(tape), windows=n, cases=[dict(c) for c in counts])
    ident = sha256(encode([(r["locus"], r["source_line_start"], r["i"], r["role"]) for r in rows])).hexdigest()
    return dict(roles=output, identity_sha256=ident)


def panel(ledger, i, seed, audit):
    tallies = {}
    for g, pages in ledger.items():
        a = Counter()
        for page in pages.values():
            for r in page["roles"].values():
                a.update(r["cases"][i])
        if a.total():
            tallies[g] = a
    groups, windows = len(tallies), sum(a.total() for a in tallies.values())
    eligible = {g: sum(a[k] for k in CLASSES) for g, a in tallies.items()}
    support = dict(windows=windows, groups=groups, eligible=sum(eligible.values()),
                   eligible_groups=sum(n > 0 for n in eligible.values()))
    support["passes"] = windows >= 500 and groups >= 20 and support["eligible"] >= 60 and support["eligible_groups"] >= 12
    census = Counter()
    for z in tallies.values():
        census.update(z)
    rates = [float(sum(F(a[c], a.total()) for a in tallies.values()) / groups)
             for c in CLASSES] if groups else None
    conditional = [float(F(census[c], support["eligible"])) for c in CLASSES] if support["eligible"] else None
    tests = {}
    for j, (name, coeff) in enumerate(TESTS.items()):
        r = tests[name] = dict(status="UNASSESSABLE")
        if support["passes"]:
            group_scores = {g: F(sum(a[k] * c for k, c in zip(CLASSES, coeff, strict=True)), a.total())
                            for g, a in tallies.items()}
            bounds = {g: [v - reference.EPS, v + reference.EPS] for g, v in group_scores.items()}
            r.update(spelling.estimate(bounds, seed + j, audit, MARGIN))
    return dict(support=support, census=dict(census), rates=rates, conditional=conditional, tests=tests)


def verdict(views):
    panels = [r["panels"]["JOINT"]["tests"] for r in views.values()]
    main = [p["CLUMP"]["status"] for p in panels]
    curve = [p["CURVE"]["status"] for p in panels]
    if "UNASSESSABLE" in main:
        return "UNASSESSABLE"
    if main == ["NEGATIVE"] * 2:
        return "ALTERNATION"
    if curve == ["NEGATIVE"] * 2:
        return "CLUMPING_WITH_WRONG_CURVE" if main == ["POSITIVE"] * 2 else "WRONG_RETENTION_CURVE"
    if main == ["POSITIVE"] * 2:
        return "CLUMPING"
    return "SMALL_ORDER_CONTRAST" if main == ["EQUIVALENT"] * 2 else "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = whole.project(entries[v], audit, budget)
        assert len(rows) == (5000, 12676)[vi]
        groups = defaultdict(lambda: defaultdict(list))
        for r in rows:
            width = len(entries[v][r["locus"]]["units"][r["i"]])
            r["features"] = features(r["word"], width)
            groups[r["group"]][r["page"]].append(r)
        ledger = {}
        for g, pages in sorted(groups.items()):
            ledger[g] = {p: page_inputs(tape, audit) for p, tape in sorted(pages.items())}
            checkpoint(dict(stage="GROUP_COMPLETE", view=v, group=g, pages=len(pages)))
        seed = 2094000 + 1000 * vi
        views[v] = dict(words=len(rows), ledger=ledger, panels={
            p: panel(ledger, j, seed + 25 * j, audit) for j, p in enumerate(PANELS)})
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    examples = list(product(range(3), repeat=4))
    assert all(pattern(w, False) == pattern(w, True) and pattern(w, False) == pattern(w[::-1], True)
               for w in examples)
    q = (F(2, 7), F(3, 7), F(2, 7))
    for h in (F(0), F(1, 20), F(1, 2), F(9, 10), F(1)):
        c = 1 - h
        kernel = [[h * int(a == b) + c * r for b, r in enumerate(q)] for a in range(3)]
        observed, total = Counter(), F(0)
        for x in examples:
            p = q[x[0]] * prod(kernel[a][b] for a, b in zip(x, x[1:]))
            total += p
            observed[pattern(x, True)] += p
        assert total == 1
        expected = [F(0)] * 3
        curvature = F(0)
        for a, b in combinations(q, 2):
            s, t = h + c * a, h + c * b
            expected[0] += 2 * c * a * b * s * t
            expected[1] += c * c * a * b * (a * t + b * s)
            expected[2] += 2 * c**3 * a * a * b * b
            curvature += 2 * c * h * h * a * b
        assert expected[0] >= expected[1] >= expected[2]
        assert expected[0] - 2 * expected[1] + expected[2] == curvature
        assert [observed[k] for k in CLASSES] == expected
    assert pattern("abab", True) == "ALTERNATING"
    assert pattern("abba", True) == "ENCLOSING"
    no = panel({}, 0, 2094000, True)
    assert verdict({"a": dict(panels=dict(JOINT=no)), "b": dict(panels=dict(JOINT=no))}) == "UNASSESSABLE"


def owned_records():
    forms = ("abc", "aaqy", "qabcy")
    chars = dict(zip("abcdefghijklmnopqrstuvwxyz", ("A" + c for c in "123456789abcdefghijklmnopq"), strict=True))
    progress = Counter()
    for row, split, folds in whole.fixture():
        words, units, spans = (row[k].copy() for k in ("tokens", "units", "spans"))
        page = row["locus_id"].rsplit(".", 1)[0]
        for i in range(1, len(words)):
            role = whole.prior.prefix.role(i, len(words))
            k = row["view"], page, role
            w = forms[(progress[k] // 2) % len(forms)]
            progress[k] += 1
            words[i] = w
            units[i] = [chars[c] for c in w]
            spans[i] = [dict(start=j, end=j + 1, code=u, rule_line=1) for j, u in enumerate(units[i])]
        yield row | dict(tokens=words, units=units, spans=spans), split, folds


def verify_producer_receipt(out, freeze, expected_path):
    spelling.verify_producer_receipt(out, freeze, expected_path)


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
        assert result["outcome"] == "CLUMPING"
        assert all(v["panels"]["JOINT"]["tests"]["CLUMP"]["effect"]["mean"] > .45
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact shape-inventory class formulas at nil and positive retention",
                     "independent stream and occupancy classification",
                     "known alternating and enclosing worlds", "full-volume clumped placement"]))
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
