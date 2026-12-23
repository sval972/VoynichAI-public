"""Compare upward and downward width steps beside exact repetitions."""
from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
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
OUT = "results/E2093"
REG = "data/metadata/E2093_registration.json"
PROTOCOL = "experiments/E2093_REPEAT_WIDTH_DIRECTION_PROTOCOL.md"
CODE = "tools/E2093.py"
HARD_SECONDS = 240
PANELS = ("TYPED", "GROUPED", "CONCORDANT", "TYPED_SAME_LINE")
MARGIN = F(1, 10)


def sign(x):
    return (x > 0) - (x < 0)


def triple(a, b, c, audit):
    if audit:
        first = a[0] == b[0]
        last = b[0] == c[0]
        if first == last:
            return "THREE" if first else "NONE", 0, 0, False
        if first:
            assert a[1:3] == b[1:3]
            side, delta = "PREFIX", [v - u for u, v in zip(b[1:3], c[1:3], strict=True)]
        else:
            assert b[1:3] == c[1:3]
            side, delta = "SUFFIX", [v - u for u, v in zip(a[1:3], b[1:3], strict=True)]
        i, j = map(sign, delta)
    else:
        if a[0] == b[0] == c[0]:
            return "THREE", 0, 0, False
        if a[0] == b[0]:
            assert a[1:3] == b[1:3]
            side, i, j = "PREFIX", sign(c[1] - b[1]), sign(c[2] - b[2])
        elif b[0] == c[0]:
            assert b[1:3] == c[1:3]
            side, i, j = "SUFFIX", sign(b[1] - a[1]), sign(b[2] - a[2])
        else:
            return "NONE", 0, 0, False
    return side, i, j, a[3] == b[3] == c[3]


def projection(typed, grouped, same_line):
    return typed, grouped, typed if typed == grouped else 0, typed if same_line else 0


def page_inputs(rows, audited):
    roles = defaultdict(list)
    for row in rows:
        roles[row["role"]].append((row["word"], len(row["word"]), row["grouped_width"], row["locus"]))
    book = {}
    for role, tape in sorted(roles.items()):
        if audited:
            slots = zip(tape, tape[1:], tape[2:])
        else:
            def rolling():
                window = deque(maxlen=3)
                for item in tape:
                    window.append(item)
                    if len(window) == 3:
                        yield tuple(window)
            slots = rolling()
        events = Counter(triple(*positions, audited) for positions in slots)
        assert events.total() == max(0, len(tape) - 2)
        book[role] = dict(words=len(tape), triples=events.total(),
                          classes=[(key, n) for key, n in sorted(events.items())])
    ident = sha256(encode([(r["locus"], r["source_line_start"], r["i"], r["role"]) for r in rows])).hexdigest()
    return dict(roles=book, identity_sha256=ident)


def aggregate(ledger, index):
    out = {}
    for g, pages in ledger.items():
        count = dict(PREFIX=[0, 0, 0], SUFFIX=[0, 0, 0])
        for p in pages.values():
            for role in p["roles"].values():
                for (side, i, j, line), n in role["classes"]:
                    if side in count:
                        k = projection(i, j, line)[index]
                        count[side][k + 1] += n
        out[g] = count
    return out


def panel(ledger, idx, seed, audit):
    count = aggregate(ledger, idx)
    sums = {g: [sum(row[k] for row in z.values()) for k in (0, 2)] for g, z in count.items()}
    eligible = {g: (down, up) for g, (down, up) in sums.items() if down + up}
    groups = len(eligible)
    n = sum(down + up for down, up in eligible.values())
    support = dict(eligible=n, groups=groups, passes=n >= 60 and groups >= 12)
    pooled = {side: [sum(v[side][j] for v in count.values()) for j in range(3)] for side in ("PREFIX", "SUFFIX")}
    result = dict(status="UNASSESSABLE", support=support, counts=pooled)
    if support["passes"]:
        endpoints = {}
        for g, (down, up) in eligible.items():
            effect = F(up - down, up + down)
            endpoints[g] = [effect - reference.EPS, effect + reference.EPS]
        result.update(spelling.estimate(endpoints, seed, audit, MARGIN))
    return result


def verdict(views):
    flags = [v["panels"]["TYPED"]["status"] for v in views.values()]
    if flags == ["POSITIVE"] * 2:
        return "ASCENDING_EXCESS"
    if flags == ["NEGATIVE"] * 2:
        return "DESCENDING_EXCESS"
    if flags == ["EQUIVALENT"] * 2:
        return "SMALL_DIRECTION"
    return "UNASSESSABLE" if "UNASSESSABLE" in flags else "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = whole.project(entries[v], audit, budget)
        assert len(rows) == (5000, 12676)[vi]
        books = defaultdict(lambda: defaultdict(list))
        for row in rows:
            row["grouped_width"] = len(entries[v][row["locus"]]["units"][row["i"]])
            books[row["group"]][row["page"]].append(row)
        ledger = {}
        for g, locs in sorted(books.items()):
            ledger[g] = {p: page_inputs(tape, audit) for p, tape in sorted(locs.items())}
            checkpoint(dict(stage="GROUP_COMPLETE", view=v, group=g, pages=len(locs)))
        seed = 2093000 + 1000 * vi
        views[v] = dict(words=len(rows), ledger=ledger, panels={
            p: panel(ledger, i, seed + 25 * i, audit) for i, p in enumerate(PANELS)})
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def exact_direction(pi, kernel, observe, forms):
    n = len(pi)
    assert sum(pi) == 1 and all(sum(r) == 1 for r in kernel + observe)
    assert all(sum(pi[i] * kernel[i][j] for i in range(n)) == pi[j] for j in range(n))
    value, support = F(0), F(0)
    for a, b, c in product(range(n), repeat=3):
        prior = pi[a] * kernel[a][b] * kernel[b][c]
        for i, j, k in product(range(len(forms)), repeat=3):
            delta = triple(forms[i], forms[j], forms[k], False)[1]
            if delta:
                p = prior * observe[a][i] * observe[b][j] * observe[c][k]
                value += p * delta
                support += p
    assert support > 0
    return value / support


def qualify():
    forms = [("a", 1, 1, "p"), ("bb", 2, 2, "p"), ("cccc", 4, 3, "q")]
    for seq in product(forms, repeat=3):
        result = triple(*seq, False)
        rev = triple(*reversed(seq), False)
        assert result == triple(*seq, True)
        assert rev == triple(*reversed(seq), True)
        assert result[1:3] == tuple(-x for x in rev[1:3])
        assert result[-1] == rev[-1]
        if result[0] in ("PREFIX", "SUFFIX"):
            assert result[0] != rev[0]
        else:
            assert result[0] == rev[0]
    risk = (F(1, 2), F(1, 3), F(1, 4))
    matrix = [[1 - risk[i] if i == j else risk[i] if j == (i + 1) % 3 else F(0)
               for j in range(3)] for i in range(3)]
    normalization = sum(1 / p for p in risk)
    pi = [1 / (normalization * p) for p in risk]
    reversal = [[pi[j] * matrix[j][i] / pi[i] for j in range(3)] for i in range(3)]
    reversible = [[(p + q) / 2 for p, q in zip(a, b, strict=True)]
                  for a, b in zip(matrix, reversal, strict=True)]
    for fidelity in (F(1), F(9, 10)):
        access = [[fidelity if i == j else (1 - fidelity) / 2 for j in range(3)] for i in range(3)]
        effect = exact_direction(pi, matrix, access, forms)
        assert effect > 0 and exact_direction(pi, reversal, access, forms) == -effect
        assert exact_direction(pi, reversible, access, forms) == 0
    no = panel({}, 0, 2093000, True)
    assert verdict({"a": dict(panels=dict(TYPED=no)), "b": dict(panels=dict(TYPED=no))}) == "UNASSESSABLE"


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
        assert result["outcome"] == "ASCENDING_EXCESS"
        assert all(.25 < v["panels"]["TYPED"]["effect"]["mean"] < .42 for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["stationary reversible and nonuniform directed probability totals",
                     "noisy emissions and exact path reversal", "exhaustive role projection cases",
                     "both full-volume directional phase routes"]))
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
