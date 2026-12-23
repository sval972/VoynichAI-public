"""Check necessary moment inequalities under stationary reversible memory."""
from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from hashlib import sha256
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
OUT = "results/E2092"
REG = "data/metadata/E2092_registration.json"
PROTOCOL = "experiments/E2092_REVERSIBLE_LAG_MOMENT_PROTOCOL.md"
CODE = "tools/E2092.py"
HARD_SECONDS = 240
PANELS = ("WIDTH", "MARKERS", "JOINT", "BOTH_WIDTHS", "EXACT_TYPED")
COEFFICIENTS = {
    "LAG3_PEAK": (0, -1, 2, -1, 0, 0),
    "EVEN_LATE": (0, -1, 0, 1, 0, 0),
    "EVEN_PEAK": (0, -1, 0, 2, 0, -1),
}
MARGIN = F(5, 1000)
WINDOW = 6
BINS = 1 << WINDOW


def features(word, canonical_width):
    typed_width = len(word)
    flags = word.startswith("q"), word.endswith("y")
    joint = (typed_width, *flags)
    return typed_width, flags, joint, (canonical_width, *joint), word


def series_mask(current, past):
    return tuple(sum(1 << j for j, record in enumerate(past) if current[i] == record[i])
                 for i in range(len(PANELS)))


def page_inputs(rows, audit):
    roles = defaultdict(list)
    for row in rows:
        roles[row["role"]].append(row["features"])
    book = {}
    for role, tape in sorted(roles.items()):
        shape = [[0] * BINS for _ in PANELS]
        if audit:
            def direct():
                for i in range(WINDOW, len(tape)):
                    yield tuple(sum(1 << (lag - 1) for lag in range(1, WINDOW + 1)
                                    if q == tape[i - lag][j]) for j, q in enumerate(tape[i]))
            iterator = direct()
        else:
            def roll():
                older = deque(maxlen=WINDOW)
                for q in tape:
                    if len(older) == WINDOW:
                        yield series_mask(q, tuple(older))
                    older.appendleft(q)
            iterator = roll()
        for masks in iterator:
            for i, mask in enumerate(masks):
                shape[i][mask] += 1
        targets = max(0, len(tape) - WINDOW)
        assert all(sum(p) == targets for p in shape)
        book[role] = dict(words=len(tape), targets=targets, masks=shape)
    ident = sha256(encode([(r["locus"], r["source_line_start"], r["i"], r["role"]) for r in rows])).hexdigest()
    return dict(roles=book, identity_sha256=ident)


def aggregate(book, projection):
    masks = {}
    for group, pages in book.items():
        counts = Counter()
        for page in pages.values():
            for row in page["roles"].values():
                counts.update(dict(enumerate(row["masks"][projection])))
        if counts.total():
            masks[group] = [counts[i] for i in range(BINS)]
    return masks


def lag_hits(counts):
    return [sum(n for mask, n in enumerate(counts) if mask & (1 << k)) for k in range(WINDOW)]


def signed(mask, coeff):
    return sum(c for j, c in enumerate(coeff) if mask & (1 << j))


def panel(book, projection, seed, audit):
    data = aggregate(book, projection)
    denominators = {g: sum(c) for g, c in data.items()}
    numerator = {g: lag_hits(c) for g, c in data.items()}
    n, ng = sum(denominators.values()), len(data)
    pooled = [sum(v[i] for v in numerator.values()) for i in range(WINDOW)]
    rates = [float(sum(F(z[i], denominators[g]) for g, z in numerator.items()) / ng)
             for i in range(WINDOW)] if ng else None
    tests = {}
    for i, (name, coeff) in enumerate(COEFFICIENTS.items()):
        indicator = [signed(m, coeff) for m in range(BINS)]
        moving = {g: sum(row[m] for m in range(BINS) if indicator[m]) for g, row in data.items()}
        n_changed, groups_changed = sum(moving.values()), sum(k > 0 for k in moving.values())
        ok = n >= 500 and ng >= 20 and n_changed >= 100 and groups_changed >= 12
        result = dict(status="UNASSESSABLE", support=dict(targets=n, groups=ng, changed=n_changed,
                                                         changed_groups=groups_changed, passes=ok))
        if ok:
            signed_sums = {g: sum(a * b for a, b in zip(row, coeff, strict=True)) for g, row in numerator.items()}
            assert all(z == sum(m * count for m, count in zip(indicator, data[g], strict=True))
                       for g, z in signed_sums.items())
            point = {g: F(z, denominators[g]) for g, z in signed_sums.items()}
            bounds = {g: [z - reference.EPS, z + reference.EPS] for g, z in point.items()}
            result.update(spelling.estimate(bounds, seed + i, audit, MARGIN))
        tests[name] = result
    return dict(tests=tests, rates=rates, pooled_hits=pooled, targets=n, groups=ng)


def verdict(views):
    flags = [v["panels"]["JOINT"]["tests"]["LAG3_PEAK"]["status"] for v in views.values()]
    if flags == ["POSITIVE"] * 2:
        return "REVERSIBLE_STATIONARY_VIOLATED"
    if flags == ["EQUIVALENT"] * 2:
        return "SMALL_PEAK"
    if flags == ["NEGATIVE"] * 2:
        return "NEGATIVE_PEAK"
    return "UNASSESSABLE" if "UNASSESSABLE" in flags else "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = whole.project(entries[v], audit, budget)
        assert len(rows) == (5000, 12676)[vi]
        groups = defaultdict(lambda: defaultdict(list))
        for row in rows:
            z = entries[v][row["locus"]]
            i = row["i"]
            row["features"] = features(row["word"], len(z["units"][i]))
            groups[row["group"]][row["page"]].append(row)
        ledger = {}
        for g, pages in sorted(groups.items()):
            ledger[g] = {p: page_inputs(data, audit) for p, data in sorted(pages.items())}
            checkpoint(dict(stage="GROUP_COMPLETE", view=v, group=g, pages=len(pages)))
        seed = 2092000 + 1000 * vi
        views[v] = dict(words=len(rows), ledger=ledger, panels={
            p: panel(ledger, i, seed + 25 * i, audit) for i, p in enumerate(PANELS)})
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def agreement(stationary, matrix, emissions):
    n = len(stationary)
    assert sum(stationary) == 1 and all(sum(row) == 1 for row in matrix + emissions)
    assert all(sum(stationary[i] * matrix[i][j] for i in range(n)) == stationary[j] for j in range(n))
    scores = [[sum(a * b for a, b in zip(emissions[i], emissions[j], strict=True))
               for j in range(n)] for i in range(n)]
    power = [[F(int(i == j)) for j in range(n)] for i in range(n)]
    rates = []
    for _ in range(WINDOW):
        power = [[sum(power[i][k] * matrix[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
        rates.append(sum(stationary[i] * power[i][j] * scores[i][j] for i in range(n) for j in range(n)))
    return rates


def deterministic_cycle(n):
    return ([F(1, n)] * n,
            [[F(int(j == (i + 1) % n)) for j in range(n)] for i in range(n)],
            [[F(int(i == j)) for j in range(n)] for i in range(n)])


def qualify():
    flow = [[2, 3, 1], [3, 1, 0], [1, 0, 3]]
    lump = [sum(r) for r in flow]
    pi = [F(x, sum(lump)) for x in lump]
    kernel = [[F(w, z) for w in row] for row, z in zip(flow, lump, strict=True)]
    emits = [[F(2, 3), F(1, 3)], [F(1, 4), F(3, 4)], [F(1, 2), F(1, 2)]]
    signs = lambda rates: [sum(c * p for c, p in zip(poly, rates, strict=True)) for poly in COEFFICIENTS.values()]
    assert all(z <= 0 for z in signs(agreement(pi, kernel, emits)))
    assert signs(agreement(*deterministic_cycle(2))) == [-2, 0, 0]
    assert signs(agreement(*deterministic_cycle(3))) == [2, 0, -1]
    assert signs(agreement(*deterministic_cycle(4))) == [-1, 1, 2]
    words = ("abc", "aaqy", "qabcy")
    rows = [dict(locus="toy", source_line_start=i, i=i, role="BODY",
                 features=features(words[i % 3], len(words[i % 3]))) for i in range(24)]
    a = page_inputs(rows, False)
    assert a == page_inputs(rows, True)
    masks = a["roles"]["BODY"]["masks"][PANELS.index("JOINT")]
    assert masks[36] == 18 and sum(masks) == 18
    assert lag_hits(masks) == [0, 0, 18, 0, 0, 18]
    no = panel({}, 2, 2092050, True)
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
            w = forms[progress[k] % len(forms)]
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
        assert result["outcome"] == "REVERSIBLE_STATIONARY_VIOLATED"
        assert all(v["panels"]["JOINT"]["tests"]["LAG3_PEAK"]["effect"]["mean"] == 2.
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["stationary rational reversible and directed alternatives", "independent six-lag masks",
                     "proper noisy emission mapping", "full-volume period-three detection"]))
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
