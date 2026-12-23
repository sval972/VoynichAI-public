"""Compare typed and variable-width grouped histories on the same surface."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2086 as spelling

base, page, encode, markers = spelling.base, spelling.page, spelling.encode, spelling.markers
prior, reference = spelling.prior, spelling.reference
SOURCE, VIEWS = spelling.SOURCE, spelling.VIEWS
OUT = "results/E2089"
REG = "data/metadata/E2089_registration.json"
PROTOCOL = "experiments/E2089_GROUPED_SURFACE_CONTEXT_PROTOCOL.md"
CODE = "tools/E2089.py"
HARD_SECONDS = 240
MODELS = ("TYPED1", "TYPED2", "GROUP1", "GROUP2", "CAL_CLOCK")
CONTRASTS = ((3, 2), (2, 1), (3, 1), (1, 0), (2, 4), (3, 4))
PANELS = {"full":(1000, 20), "novel":(150, 15), "novelty":(500, 20), "repeats":(500, 20)}


ALPHABET = spelling.prior.whole.ALPHABET


def input_rows(raw, entries, audit, budget):
    span_records = {v: {} for v in VIEWS}
    for line in raw.splitlines():
        if not line.strip():
            continue
        source = json.loads(line)
        if source["view"].endswith("|strict-v1"):
            v, l = source["source"] + "_EVA", source["locus_id"]
            assert l not in span_records[v]
            spans = source["spans"][1:]
            assert sha256(encode(spans)).hexdigest() == entries[v][l]["unit_span_digest"]
            span_records[v][l] = spans
    result = {}
    for v in VIEWS:
        assert span_records[v].keys() == entries[v].keys()
        rows = prior.whole.project(entries[v], audit, budget)
        for r in rows:
            l, i, w = r["locus"], r["i"], r["word"]
            spans = span_records[v][l][i - 1]
            units = tuple(x["code"] for x in spans)
            assert units == tuple(entries[v][l]["units"][i])
            parts = tuple(w[x["start"]:x["end"]] for x in spans)
            assert "".join(parts) == w and min(map(len, parts)) > 0
            r.update(units=units, parts=parts)
        result[v] = rows
    return result


def fragment_inventory(build, alphabet):
    mapping = {}
    for row in build:
        for unit, part in zip(row["units"], row["parts"], strict=True):
            assert mapping.setdefault(unit, part) == part
    assert len(set(mapping.values())) == len(mapping)
    missing = sorted(set(alphabet) - set(mapping.values()))
    for c in missing:
        assert "~" + c not in mapping
        mapping["~" + c] = c
    keys = sorted(mapping)
    return keys, tuple(mapping[k] for k in keys), missing


def transitions(rows, alphabet, audit):
    n = len(alphabet)
    mono = np.zeros((n + 1, n + 1), dtype=np.int64)
    tri = np.zeros((n + 1, n, n + 1), dtype=np.int64)
    for seq in rows:
        tape = (n, *seq, n)
        if audit:
            for i in range(1, len(tape)):
                mono[tape[i - 1], tape[i]] += 1
                if i >= 2:
                    tri[tape[i - 2], tape[i - 1], tape[i]] += 1
        else:
            first, second = zip(*zip(tape, tape[1:]), strict=True)
            np.add.at(mono, (first, second), 1)
            a, b, c = zip(*zip(tape, tape[1:], tape[2:]), strict=True)
            np.add.at(tri, (a, b, c), 1)
    totals = mono.sum(axis=0)
    backoff = (10 * totals + 1) / (10 * totals.sum() + n + 1)
    one = (mono + 20 * backoff) / (mono.sum(axis=1, keepdims=True) + 20)
    start = one[n, :n] / one[n, :n].sum()
    order1 = np.broadcast_to(one[:n], (n + 1, n, n + 1)).copy()
    denom = tri.sum(axis=2, keepdims=True) + 20
    order2 = tri / denom + order1 * (20 / denom) if audit else (tri + 20 * order1) / denom
    result = np.stack((order1, order2))
    assert result.min() > 0 and np.max(np.abs(result.sum(axis=3) - 1.)) < 1e-12
    return start, result


def output_width(start, law, spellings, cap, audit):
    n = len(start)
    lengths = np.array(list(map(len, spellings)))
    pieces = [(width, np.flatnonzero(lengths == width)) for width in sorted(set(lengths))]
    values = np.zeros(cap + 1)
    if audit:
        tail = np.zeros((cap + 1, n + 1, n))
        tail[0] = law[:, :, n]
        for need in range(1, cap + 1):
            for width, pick in pieces:
                if width <= need:
                    tail[need] += np.einsum("abj,bj->ab", law[:, :, pick], tail[need - width, :n, pick].T)
                    values[need] += fsum(start[j] * tail[need - width, n, j] for j in pick)
    else:
        prefixes = np.zeros((cap + 1, n + 1, n))
        for width, pick in pieces:
            if width <= cap:
                prefixes[width, n, pick] += start[pick]
        for used in range(1, cap + 1):
            values[used] = np.sum(prefixes[used] * law[:, :, n])
            for width, pick in pieces:
                if used + width <= cap:
                    prefixes[used + width, :n][:, pick] += np.einsum("ab,abj->bj", prefixes[used], law[:, :, pick])
    assert values[1:].min() > 0. and values.sum() <= 1. + 1e-10
    return values


def surface(word, start, tables, spellings, prefixes, audit):
    """Sum every latent path with the exact typed surface."""
    stop = len(start)
    end = len(word)
    matching = [tuple((j, at + len(spellings[j])) for j in prefixes[c] if word.startswith(spellings[j], at))
                for at, c in enumerate(word)]
    counts = [1] + [0] * end
    for i, next_atoms in enumerate(matching):
        for _, offset in next_atoms:
            counts[offset] += counts[i]

    if audit:
        @lru_cache(maxsize=None)
        def remain(offset, a, b):
            if offset == end:
                return tuple(tables[:, a, b, stop])
            terms = [(tables[:, a, b, j], remain(dest, b, j)) for j, dest in matching[offset]]
            return tuple(fsum(p[k] * q[k] for p, q in terms) for k in range(2))

        terms = [(start[j], remain(dest, stop, j)) for j, dest in matching[0]]
        values = tuple(fsum(a * p[k] for a, p in terms) for k in range(2))
    else:
        forward = [defaultdict(lambda: np.zeros(2)) for _ in range(end + 1)]
        for j, dest in matching[0]:
            forward[dest][stop, j] += start[j]
        for at in range(1, end):
            for (a, b), mass in forward[at].items():
                for j, dest in matching[at]:
                    forward[dest][b, j] += mass * tables[:, a, b, j]
        values = tuple(fsum(p[k] * tables[k, a, b, stop] for (a, b), p in forward[end].items()) for k in range(2))
    assert counts[end] >= 1 and min(values) > 0.
    return values, counts[end]


def fitted_laws(build, cap, audit, budget):
    typed, stock, _, typed_info = spelling.fitted_laws(build, cap, audit, budget)
    keys, sequence, fallback = fragment_inventory(build, ALPHABET)
    assert len(keys) <= 96 and all(set(s) <= set(ALPHABET) for s in sequence)
    index = {x: i for i, x in enumerate(keys)}
    offsets = {c: [j for j, s in enumerate(sequence) if s.startswith(c)] for c in ALPHABET}
    params, widths = {}, {}
    for role in typed_info["widths"]:
        rows = [tuple(index[u] for u in r["units"]) for r in build if r["role"] == role]
        start, tables = transitions(rows, sequence, audit)
        widths[role] = [output_width(start, t, sequence, cap, audit).tolist() for t in tables]
        params[role] = start, tables
        budget()

    @lru_cache(maxsize=20000)
    def atom_prob(word, role):
        return surface(word, *params[role], sequence, offsets, audit)

    @lru_cache(maxsize=20000)
    def bits(word, role):
        a, b, c = typed(word, role)
        raw, _ = atom_prob(word, role)
        n = len(word)
        common = log2(typed_info["widths"][role][2][n])
        grouped = tuple(common + log2(p / width[n]) for p, width in zip(raw, widths[role], strict=True))
        assert max(*grouped, a, b, c) <= common + 1e-9
        return a, b, *grouped, c

    def inspect(row):
        word, role = row["word"], row["role"]
        raw, path_count = atom_prob(word, role)
        units = row["units"]
        if any(u not in index for u in units):
            return path_count > 1, None
        symbols = tuple(index[u] for u in units)
        assert "".join(sequence[u] for u in symbols) == word
        start, table = params[role]
        stop = len(start)
        path = (stop, *symbols, stop)
        edges = zip(path, path[1:], path[2:])
        mass = start[symbols[0]] * np.prod([table[:, a, b, c] for a, b, c in edges], axis=0)
        share = [float(p / d) for p, d in zip(mass, raw, strict=True)]
        assert min(share) > 0. and max(share) <= 1. + 1e-12
        return path_count > 1, share

    novelty = {}
    for role in params:
        scored = [bits(w, role) for w in sorted(stock)]
        pred = [1. - fsum(2**p[i] for p in scored) for i in range(len(MODELS))]
        assert all(0. < x < 1. for x in pred)
        novelty[role] = pred
        budget()
    fit = dict(widths=typed_info["widths"], atomic_widths=widths, inventory_size=len(keys),
               inventory_hash=sha256(encode(list(zip(keys, sequence, strict=True)))).hexdigest(),
               literal_fallback=sorted(fallback), typed=typed_info)
    return (bits, stock, novelty, fit), inspect


def summarize(book, panel, seed, audit):
    data = {
        g: [r for r in rows if (panel != "novel" or r[1]) and (panel != "repeats" or r[4] is not None)]
        for g, rows in book.items()
    }
    data = {g: rows for g, rows in data.items() if rows}
    slots, groups = sum(map(len, data.values())), len(data)
    required_slots, required_groups = PANELS[panel]
    ok = slots >= required_slots and groups >= required_groups
    if panel in ("full", "novel"):
        metrics = [(MODELS[i] + "_OVER_" + MODELS[j], lambda r, i=i, j=j: r[2][i] - r[2][j])
                   for i, j in CONTRASTS]
        margin = reference.MARGIN
    elif panel == "novelty":
        metrics = [(name, lambda r, i=i: r[1] - r[3][i]) for i, name in enumerate(MODELS)]
        margin = Fraction(5, 100)
    else:
        metrics = [(name, lambda r, i=i: r[4] - r[5][i]) for i, name in enumerate(MODELS)]
        margin = Fraction(5, 1000)
    tests = {}
    for i, (name, delta) in enumerate(metrics):
        tests[name] = dict(status="UNASSESSABLE")
        if ok:
            rates = {}
            for g, rows in data.items():
                mean = Fraction(str(fsum(map(delta, rows)))) / len(rows)
                rates[g] = [mean - reference.EPS, mean + reference.EPS]
            tests[name] = spelling.estimate(rates, seed + i, audit, margin)
    return dict(support=dict(slots=slots, groups=groups, passes=ok), tests=tests)


def verdict(views):
    def supported(name):
        return [v["panels"]["full"]["tests"][name]["status"] for v in views.values()]

    remaining = supported("GROUP2_OVER_GROUP1")
    one_over_typed = supported("GROUP1_OVER_TYPED2")
    if remaining == ["POSITIVE"] * 2:
        return "LONGER_GROUPED_CONTEXT_PERSISTS"
    if remaining == ["EQUIVALENT"] * 2 and all(v in ("EQUIVALENT", "POSITIVE") for v in one_over_typed):
        return "TESTED_GROUPING_SUFFICIENT"
    return "UNASSESSABLE" if "UNASSESSABLE" in remaining + one_over_typed else "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    original = input_rows(raw, entries, audit, budget)
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = original[v]
        assert len(rows) == (5000, 12676)[vi]
        cap = max(len(r["word"]) for r in rows)
        cohort = {r["group"] for r in rows}
        fits, inspect, receipts = {}, {}, {}
        for f in sorted({r["fold"] for r in rows}):
            build = [r for r in rows if r["fold"] != f]
            seen = {r["group"] for r in build}
            held = {g for g in cohort if folds[g] == f}
            assert seen and held and not seen & held and seen | held == cohort
            fits[f], inspect[f] = fitted_laws(build, cap, audit, budget)
            receipts[str(f)] = dict(train=sorted(seen), held=sorted(held), train_slots=len(build), fit=fits[f][-1])
            checkpoint(dict(stage="FIT_COMPLETE", view=v, fold=f, train_slots=len(build)))
        book = spelling.score(rows, fits, budget)
        count, pairs = defaultdict(Counter), defaultdict(list)
        for i, row in enumerate(rows):
            if i % 256 == 0:
                budget()
            ambiguous, share = inspect[row["fold"]](row)
            g = row["group"]
            count[g].update(words=1, ambiguous=int(ambiguous), canonical_present=int(share is not None))
            if share:
                pairs[g].append(share)
        paths = {g: dict(count[g], share_totals=[fsum(x[k] for x in pairs[g]) for k in range(2)]) for g in book}
        seed = 2089000 + 1000 * vi
        views[v] = dict(fits=receipts, ledger=book, paths=paths, slots=len(rows), max_width=cap,
                        panels={k: summarize(book, k, seed + 100 * j, audit) for j, k in enumerate(PANELS)})
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    spelling.qualify()
    registry = ("a", "b", "ab", "aa", "bba")
    fakes = [
        [0, 2, 4], [2, 2, 0], [0, 1, 0], [3, 4], [2, 1],
        [3, 3, 0], [1, 0], [0, 3], [1, 3, 2], [4, 0],
    ]
    prefix = {x: [i for i, s in enumerate(registry) if s.startswith(x)] for x in "ab"}
    assert fragment_inventory([dict(units=("A1", "A2"), parts=("aa", "a"))], "ab")[2] == ["b"]
    for audit in (False, True):
        start, table = transitions(fakes, registry, audit)
        exact = {}
        n = len(registry)

        def every(path, word, p):
            if path:
                a, b = (n, *path)[-2:]
                exact.setdefault(word, []).append(p * table[:, a, b, n])
            for j, part in enumerate(registry):
                if len(word) + len(part) <= 6:
                    weight = start[j] if not path else table[:, a, b, j]
                    every((*path, j), word + part, p * weight)

        every((), "", np.ones(2))
        mass = np.stack([output_width(start, t, registry, 6, audit) for t in table])
        for width in range(1, 7):
            total = np.zeros(2)
            for chars in product("ab", repeat=width):
                w = "".join(chars)
                raw, paths = surface(w, start, table, registry, prefix, audit)
                assert paths == len(exact[w])
                assert max(abs(raw - np.sum(exact[w], axis=0))) < 1e-13
                total += raw
            assert max(abs(total - mass[:, width])) < 1e-13
        assert len(exact["ab"]) == 2
        assert len(exact["a"]) == len(exact["ba"]) == 1
        no = summarize({}, "full", 2089000, audit)
        assert verdict({"a": dict(panels=dict(full=no)), "b": dict(panels=dict(full=no))}) == "UNASSESSABLE"


def owned_records():
    groups = {"da": "Z1", "ai": "Z2", "ee": "Z3", "ol": "Z4", "ch": "Z5", "in": "Z6",
              "ab": "Z7", "ra": "Z8", "dy": "Z9"}
    literals = dict(zip("abcdefghijklmnopqrstuvwxyz", ("A" + c for c in "123456789abcdefghijklmnopq"), strict=True))
    for row, split, folds in prior.whole.fixture():
        grouped, all_spans = [], []
        for w in row["tokens"]:
            at, spans = 0, []
            while at < len(w):
                part = w[at:at + 2]
                atom = groups.get(part)
                width = 2 if atom else 1
                spans.append(dict(start=at, end=at + width, code=atom or literals[w[at]], rule_line=1))
                at += width
            all_spans.append(spans)
            grouped.append([s["code"] for s in spans])
        yield row | dict(units=grouped, spans=all_spans), split, folds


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
        assert all(p["support"]["passes"] for v in result["views"].values() for p in v["panels"].values())
        assert all(sum(row["ambiguous"] for row in v["paths"].values()) >= 1000
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["all typed strings and compatible unit paths enumerated on a small alphabet",
                     "distinct forward and backward probabilities", "variable spans on both full-scale paths",
                     "strong typed reference and precise per-role common widths"]))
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
