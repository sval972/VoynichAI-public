"""Test grouped context at cuts forcing an identical state for first order."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
# Transitive experiment reuse adds deep imports under the verification launcher.
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2089 as grouped

spelling = grouped.spelling
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
reference = grouped.reference
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2091"
REG = "data/metadata/E2091_registration.json"
PROTOCOL = "experiments/E2091_FORCED_ATOM_CUT_PROTOCOL.md"
CODE = "tools/E2091.py"
HARD_SECONDS = 240
LIMITS = {"ALL": (100, 12, 40, 10), "STOCK_MATCHED": (40, 10, 20, 8)}
TESTS = ("GROUP2_FAIR", "TYPED2_FAIR", "CAL_CLOCK_FAIR", "GROUP2_TYPED2", "GROUP2_CAL_CLOCK")
GUARD = 1e-9


def cut_check(spellings, audit):
    pieces = tuple(sorted(set(spellings)))

    @lru_cache(maxsize=20000)
    def crosses(word, cut):
        for part in pieces:
            n = len(part)
            if audit:
                for width in range(1, n):
                    i, j = cut - width, cut + n - width
                    if i >= 0 and j <= len(word) and word[i:j] == part:
                        return True
            else:
                for i in range(max(0, cut - n + 1), min(cut, len(word) - n + 1)):
                    if word.startswith(part, i):
                        return True
        return False

    @lru_cache(maxsize=20000)
    def boundary(part, last):
        if audit:
            return tuple(q for q in pieces if len(q) <= len(part) and
                         (q == part[-len(q):] if last else q == part[:len(q)]))
        test = part.endswith if last else part.startswith
        return tuple(q for q in pieces if test(q))

    def mode(a, b, x, y, cut):
        if any(crosses(w, cut) for w in (a, b, x, y)):
            return "CROSSING"
        left, other = boundary(a[:cut], True), boundary(b[:cut], True)
        right, opposite = boundary(a[cut:], False), boundary(b[cut:], False)
        assert left and right and other and opposite
        before = len(left) == 1 and left == other
        after = len(right) == 1 and right == opposite
        if before and after:
            return "BOTH"
        if before:
            return "LEFT"
        return "RIGHT" if after else "UNFORCED"

    return mode


def shape(word, profile):
    return len(word), word.startswith("q"), word.endswith("y"), tuple(sorted(profile.items()))


def disposition(a, b, x, y, stock):
    if (a, b) == (x, y):
        return "UNCHANGED"
    if (a, b) == (y, x):
        return "WHOLE_RELABEL"
    if x == y or x in stock - {a, b} or y in stock - {a, b}:
        return "COLLISION"
    return None


def matched_stock(a, b, x, y, fitted):
    return int(a in fitted) + int(b in fitted) == int(x in fitted) + int(y in fitted)


def gain_pair(bits, a, b, x, y, roles, audit):
    a_odds, s_odds, t_odds, c_odds = (
        spelling.related.assignment(a, b, x, y, roles,
                                    lambda w, r, j=j: bits(w, r)[j], audit)
        for j in (2, 3, 1, 4)
    )
    assert abs(a_odds) <= GUARD
    group, typed, cal = (reference.probability(v, audit)[1] for v in (s_odds, t_odds, c_odds))
    return (group, typed, cal, group - typed, group - cal), abs(s_odds) > GUARD, abs(a_odds)


def group_choices(rows, bits, fit_stock, fit_pieces, audit, budget):
    parse_cut = cut_check(fit_pieces, audit)
    pages = defaultdict(lambda: defaultdict(Counter))
    for r in rows:
        pages[r["page"]][r["word"]][r["role"]] += 1
    proof = sha256()
    census = Counter()
    gains = {k: [] for k in LIMITS}
    modes = {k: Counter() for k in LIMITS}
    movers = Counter()
    max_guard = 0.
    case_count = 0
    for site, word_profiles in sorted(pages.items()):
        live = set(word_profiles)
        buckets = defaultdict(list)
        for w, profile in sorted(word_profiles.items()):
            if len(w) >= 5:
                buckets[shape(w, profile)].append(w)
        for key, words in sorted(buckets.items()):
            widths, _, _, roles = key
            for a, b in combinations(words, 2):
                counted = set()
                for cut in sorted({widths // 2, (widths + 1) // 2}):
                    case_count += 1
                    if case_count % 128 == 0:
                        budget()
                    x, y = a[:cut] + b[cut:], b[:cut] + a[cut:]
                    change = (x, y)
                    state = disposition(a, b, x, y, live)
                    if not state:
                        state = parse_cut(a, b, x, y, cut)
                    if state in ("LEFT", "RIGHT", "BOTH") and change in counted:
                        state = "DUPLICATE"
                    census[state] += 1
                    matched = False
                    if state in ("LEFT", "RIGHT", "BOTH"):
                        counted.add(change)
                        matched = matched_stock(a, b, x, y, fit_stock)
                        assert shape(x, word_profiles[a]) == shape(a, word_profiles[a])
                        assert shape(y, word_profiles[b]) == shape(b, word_profiles[b])
                        effect, moves, guard = gain_pair(bits, a, b, x, y, roles, audit)
                        max_guard = max(guard, max_guard)
                        for k in (LIMITS if matched else ("ALL",)):
                            gains[k].append(effect)
                            modes[k][state] += 1
                            movers[k] += int(moves)
                    proof.update(encode([site, a, b, cut, state, matched]))
    result = {}
    for k, rows in gains.items():
        result[k] = dict(legal=len(rows), moving=movers[k], modes=dict(modes[k]),
                         score_sums=[fsum(r[j] for r in rows) for j in range(len(TESTS))])
    return dict(census=dict(census), proof=proof.hexdigest(), max_first_order_odds=max_guard,
                words=sum(sum(x.values()) for z in pages.values() for x in z.values()),
                pages=len(pages), panels=result)


def assess(book, subset, seed, audit):
    active = {g: r["panels"][subset] for g, r in book.items() if r["panels"][subset]["legal"]}
    rows = list(active.values())
    measured = (sum(r["legal"] for r in rows), len(rows), sum(r["moving"] for r in rows),
                sum(r["moving"] > 0 for r in rows))
    ok = all(a >= b for a, b in zip(measured, LIMITS[subset], strict=True))
    support = dict(legal=measured[0], groups=measured[1], moving=measured[2], moving_groups=measured[3], passes=ok)
    result = {}
    for i, k in enumerate(TESTS):
        test = result[k] = dict(status="UNASSESSABLE")
        if ok:
            scores = {}
            for g, r in active.items():
                bits = F(str(r["score_sums"][i])) / r["legal"]
                scores[g] = [bits - reference.EPS, bits + reference.EPS]
            test.update(spelling.estimate(scores, seed + i, audit, reference.MARGIN))
    return dict(support=support, tests=result)


def verdict(views):
    flags = [r["panels"]["ALL"]["tests"]["GROUP2_FAIR"]["status"] for r in views.values()]
    if flags == ["POSITIVE"] * 2:
        return "POSITIONAL_FIRST_ORDER_INADEQUATE"
    return "UNASSESSABLE" if "UNASSESSABLE" in flags else "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    original, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    projected = grouped.input_rows(raw, original, audit, budget)
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = projected[v]
        assert len(rows) == (5000, 12676)[vi]
        cap = max(len(r["word"]) for r in rows)
        cohort = {r["group"] for r in rows}
        by_group = defaultdict(list)
        for r in rows:
            by_group[r["group"]].append(r)
        details, scope = {}, {}
        for f in sorted({r["fold"] for r in rows}):
            hold = {g for g in cohort if folds[g] == f}
            build = [r for r in rows if r["fold"] != f]
            fit_groups = {r["group"] for r in build}
            assert fit_groups and hold and not fit_groups & hold and fit_groups | hold == cohort
            (bits, fit_stock, _, fit), _ = grouped.fitted_laws(build, cap, audit, budget)
            ids, parts, _ = grouped.fragment_inventory(build, grouped.ALPHABET)
            assert sha256(encode(list(zip(ids, parts, strict=True)))).hexdigest() == fit["inventory_hash"]
            scope[str(f)] = dict(train=sorted(fit_groups), held=sorted(hold), train_slots=len(build),
                                 map_size=len(ids), map_sha=fit["inventory_hash"])
            for g in sorted(hold):
                details[g] = group_choices(by_group[g], bits, fit_stock, parts, audit, budget)
                k = details[g]["panels"]["ALL"]["legal"]
                checkpoint(dict(stage="GROUP_COMPLETE", view=v, group=g, legal=k))
        seed = 2091000 + 1000 * vi
        views[v] = dict(slots=len(rows), fits=scope, ledger=details,
                        panels={kind: assess(details, kind, seed + 100 * j, audit)
                                for j, kind in enumerate(LIMITS)})
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def positional(word, pieces, prefer_second):
    """Exact positive position-aware path sum on the owned fixture only."""
    stop = "_"

    def weights(prev, prevprev, offset):
        choices = (*pieces, stop) if offset else pieces
        key = sum(map(ord, prev)) + 5 * offset + 3 * len(word)
        row = {piece: 1 + (key + 7 * i) % 17 for i, piece in enumerate(choices)}
        if prefer_second and prev == "c":
            target = {"ab": "t", "db": "m"}.get(prevprev)
            if target in row:
                row[target] += 600
        size = sum(row.values())
        return {piece: F(n, size) for piece, n in row.items()}

    @lru_cache(maxsize=None)
    def visit(offset, p2, p1):
        table = weights(p1, p2, offset)
        if offset == len(word):
            return table[stop]
        return sum(table[t] * visit(offset + len(t), p1, t) for t in pieces if word.startswith(t, offset))

    return visit(0, "", "")


def qualify():
    grouped.qualify()
    a, b, x, y = ("abctol", "dbcmnr", "abcmnr", "dbctol")
    pieces = tuple("abcdtlomnr") + ("ab", "db", "ol")
    for audit in (False, True):
        top = cut_check(pieces, audit)
        assert top(a, b, x, y, 3) == "LEFT"
        right = cut_check(tuple("abcdtlomnr") + ("ab", "db", "ol"), audit)
        assert right(a, "dbdtmn", "abctmn", "dbdtol", 3) == "RIGHT"
        assert cut_check(pieces + ("ct",), audit)(a, b, x, y, 3) == "CROSSING"
        assert cut_check(pieces + ("bc",), audit)(a, b, x, y, 3) == "UNFORCED"
        assert disposition(a, b, a, b, {a, b}) == "UNCHANGED"
        assert disposition(a, b, b, a, {a, b}) == "WHOLE_RELABEL"
        assert disposition(a, b, x, y, {a, b, x}) == "COLLISION"
        assert matched_stock(a, b, x, y, {a, x}) and not matched_stock(a, b, x, y, {a, b})
        no = assess({}, "ALL", 2091000, audit)
        assert verdict({"a": dict(panels=dict(ALL=no)), "b": dict(panels=dict(ALL=no))}) == "UNASSESSABLE"
    first = [positional(w, pieces, False) for w in (a, b, x, y)]
    second = [positional(w, pieces, True) for w in (a, b, x, y)]
    assert min(first + second) > 0
    assert first[0] * first[1] == first[2] * first[3]
    assert second[0] * second[1] > second[2] * second[3]
    right = [positional(w, pieces, False) for w in (a, "dbdtmn", "abctmn", "dbdtol")]
    assert right[0] * right[1] == right[2] * right[3]


def owned_records():
    replacements = ("abctol", "dbcmnr", "ebctnr", "fbcmol")
    literals = dict(zip("abcdefghijklmnopqrstuvwxyz", ("A" + c for c in "123456789abcdefghijklmnopq"), strict=True))
    fragments = {"ab": "Z7", "db": "X1", "eb": "X2", "fb": "X3", "ol": "Z4"}
    for row, split, folds in grouped.owned_records():
        words, units, spans = (row[k].copy() for k in ("tokens", "units", "spans"))
        n = 4 if len(words) >= 7 else 2 if len(words) >= 5 else 0
        for i, w in enumerate(replacements[:n], 2):
            at, seq = 0, []
            while at < len(w):
                u = fragments.get(w[at:at + 2])
                end = at + (2 if u else 1)
                seq.append(dict(start=at, end=end, code=u or literals[w[at]], rule_line=1))
                at = end
            words[i], spans[i], units[i] = w, seq, [t["code"] for t in seq]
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
        assert all(v["panels"]["ALL"]["support"]["passes"] for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["two independently tested forced boundaries and forbidden crossings",
                     "exact position-specific first-order tie with ambiguous spelling paths",
                     "known second-order directional advantage", "both full-volume paths and support"]))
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
