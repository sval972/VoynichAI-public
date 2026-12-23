"""Measure rank constraints across a conditioned within-word cut."""
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
from random import Random
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1465 as runtime

base, archive, encode = runtime.base, runtime.archive, runtime.encode
OUT = "results/E1467"
REG = "data/metadata/E1467_registration.json"
CAP = runtime.CAP
sources = runtime.sources


def prepare(frame, audit):
    records, design, scoring = [], defaultdict(list), defaultdict(list)
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        words = line["line"].split(" ")
        targets = []
        for i, word in enumerate(words[1:-1], 1):
            if len(word) < 6:
                continue
            if audit:
                left, right = word[:3], word[3:]
                a, b, c = left[-1]+right[0], left[-2], right[1]
            else:
                a, b, c = word[2:4], word[1], word[4]
            targets.append([i, a, b, c])
            population = design if row["fold"] < 2 else scoring
            population[a].append((row["group"], b, c))
        row.update(word_count=len(words), targets=targets)
    return records, design, scoring


def margins(data):
    return [Counter(row[i] for row in data) for i in (1, 2)]


def categories(left, right):
    signs = left.keys() & right.keys()
    return sorted(signs, key=lambda sign: (-min(left[sign], right[sign]), sign))[:2]


def totals(rows, cols, projected):
    result = []
    for counts, names in zip((rows, cols), projected, strict=True):
        first, second = (counts[s] for s in names)
        result.append([first, second, counts.total()-first-second])
    return result


def choose(designs):
    output, qualified = {}, []
    for anchor in sorted(set.union(*(set(d) for d in designs))):
        rows = [d.get(anchor, []) for d in designs]
        counters = [margins(data) for data in rows]
        chosen = [categories(a, b) for a, b in zip(*counters, strict=True)]
        ns = [len(r) for r in rows]
        groups = [len({g for g, _, _ in r}) for r in rows]
        entry = dict(words=ns, groups=groups, raw_margins=[[dict(c) for c in pair] for pair in counters],
                     categories=chosen, passes=False)
        output[anchor] = entry
        if any(len(c) != 2 for c in chosen):
            continue
        projected = [totals(*pair, chosen) for pair in counters]
        minimum = min(x for pair in projected for m in pair for x in m)
        passes = min(ns) >= 30 and min(groups) >= 6 and minimum >= 5
        entry.update(projected=projected, passes=passes)
        if passes:
            qualified.append((-minimum, -min(ns), -min(groups), anchor))
    selected = min(qualified)[-1] if qualified else None
    return selected, output


def bin_for(glyph, signs):
    return signs.index(glyph) if glyph in signs else 2


def tabulate(rows, chosen, audit):
    left, right = chosen
    groups = defaultdict(list)
    for group, a, b in rows:
        groups[group].append((bin_for(a, left), bin_for(b, right)))
    result = {}
    for group, pairs in sorted(groups.items()):
        if audit:
            r, c = np.array(pairs).T
            table = np.zeros((3, 3), dtype=int)
            np.add.at(table, (r, c), 1)
            result[group] = table.tolist()
        else:
            counts = Counter(pairs)
            result[group] = [[counts[i, j] for j in range(3)] for i in range(3)]
    return result


def singular(table, audit):
    if audit:
        zero = np.zeros_like(table)
        values = np.linalg.eigvalsh(np.block([[zero, table], [table.T, zero]]))
        return np.maximum(values[-1:-4:-1], 0.0)
    return np.linalg.svd(table, compute_uv=False)


def score(tables, seed, audit):
    mats = np.array(list(tables.values()), dtype=float)
    n = len(mats)
    normalized = mats/mats.sum(axis=(1, 2))[:, None, None]
    observed = normalized.mean(axis=0)
    rng = Random(seed)
    selections = [[rng.randrange(n) for _ in range(n)] for _ in range(2000)]
    if audit:
        occurrences = np.array([np.bincount(s, minlength=n) for s in selections])
        draws = (occurrences @ normalized.reshape(n, 9)/n).reshape(-1, 3, 3)
    else:
        draws = normalized[selections].mean(axis=1)
    errors = np.linalg.norm(draws-observed, axis=(1, 2))
    radius = float(np.sort(errors)[1899])
    values = singular(observed, audit)
    return dict(matrix=observed.tolist(), singular_values=values.tolist(), radius=radius,
                lower_bounds=(values-radius).tolist(), bootstrap_distances=errors.tolist())


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for view in base.VIEWS:
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[view] = prepare(frame, audit)
    selected, design = choose([p[1] for p in prepared.values()])
    views = {v: dict(records=p[0]) for v, p in prepared.items()}
    result = dict(anchor=selected, design=design, views=views)
    if selected is None:
        return result | dict(outcome="UNASSESSABLE_DESIGN")
    chosen = design[selected]["categories"]
    for view, (_, _, data) in prepared.items():
        selected_rows = data.get(selected, [])
        tables = tabulate(selected_rows, chosen, audit)
        projected = totals(*margins(selected_rows), chosen)
        assert sum(sum(map(sum, rows)) for rows in tables.values()) == len(selected_rows)
        passes = len(selected_rows) >= 80 and len(tables) >= 12 and min(map(min, projected)) >= 8
        views[view].update(support=dict(words=len(selected_rows), groups=len(tables), margins=projected),
                           passes=passes, tables=tables)
    if not all(v["passes"] for v in views.values()):
        return result | dict(outcome="UNASSESSABLE_SUPPORT")
    for i, data in enumerate(views.values()):
        data["scores"] = score(data["tables"], 1467000+i, audit)
    if all(v["scores"]["lower_bounds"][2] > .005 for v in views.values()):
        outcome = "ABOVE_TWO"
    elif all(v["scores"]["lower_bounds"][1] > .005 for v in views.values()):
        outcome = "CONTEXT_DEPENDENCE_ONLY"
    else:
        outcome = "UNRESOLVED"
    return result | dict(outcome=outcome)


def selfcheck(audit):
    # Restrict each side of a two-state joint law, independently.
    left = np.array([[1, 2], [2, 1], [1, 1], [4, 3]])
    right = np.array([[1, 3, 2, 5], [3, 2, 2, 1]])
    joint = (left @ right)[:3, :3].astype(float)
    joint /= joint.sum()
    values = singular(joint, audit)
    assert values[1] > .01 and values[2] < 1e-12
    assert np.allclose(singular(np.eye(3)/3, audit), [1/3]*3, atol=1e-12)
    fixture = [dict(source_index=f, locus=str(f), page="p", group=str(f), fold=f,
                    line="oo aadere aapode oo") for f in range(5)]
    records, design, scoring = prepare(fixture, audit)
    assert len(records) == 5 and design["de"] == [("0", "a", "r"), ("1", "a", "r")]
    assert scoring["de"] == [(str(f), "a", "r") for f in (2, 3, 4)]
    assert choose([design, design])[0] is None
    data = [(str(i % 8), a, b) for i in range(10) for a in "ade" for b in "ade"]
    anchor, info = choose([{"in":data}, {"in":list(reversed(data))}])
    assert anchor == "in" and info["in"]["categories"] == [["a", "d"]]*2
    tables = tabulate(data, [["a", "d"]]*2, audit)
    assert tables == tabulate(data, [["a", "d"]]*2, not audit)
    assert score(tables, 17, audit)["radius"] < 1e-12
    rows = [dict(source_index=i, locus="l"*152, page="p"*16, group="g"*16, fold=i % 5, word_count=63,
                 targets=[[j, "od", "y", "a"] for j in range(35)]) for i in range(1700)]
    full = dict(views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(full)
    assert len(raw)+32768 < CAP and json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == full
    return len(raw)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: restricted rank and cluster radius and {owned_bytes:,}-byte owned envelope passed")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path, digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path, allowed[path], cap=CAP))

            result = evaluate(read, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            path = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {path: base.sha(path)}
            base.near(result, base.readgz(path), "two-state cut rank")
        output = f"{OUT}/{phase}.json.gz"
        raw = encode(result)
        assert len(raw) < CAP
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        views = {v: {k: val for k, val in d.items() if k not in ("records", "tables")} for v, d in result["views"].items()}
        for d in views.values():
            if "scores" in d:
                d["scores"] = {k: x for k, x in d["scores"].items() if k != "bootstrap_distances"}
        receipt = dict(anchor=result["anchor"], status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       outputs={output: base.sha(output)}, archive_bytes=len(raw), sources_consumed=consumed,
                       seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
