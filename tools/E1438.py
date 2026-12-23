"""Compare a local word-junction forecast with and without gallows form."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1431 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1438"
REG = "data/metadata/E1438_registration.json"
CAP = prior.CAP


def sources():
    return {phase: prior.inputs.sources() for phase in ("producer", "auditor")}


def prepare(frame, audit):
    records, events = [], []
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        words = line["line"].split(" ")
        parsed = [base.segment(w, audit) for w in words]
        excluded = [i for i, units in enumerate(parsed) if units is None]
        if excluded:
            row["excluded_words"] = excluded
            continue
        for i, units in enumerate(parsed[:-1]):
            gallows = [(j, mark) for j, u in enumerate(units) if (mark := prior.glyph(u))]
            if len(gallows) != 1:
                continue
            j, (form, g) = gallows[0]
            if len(units)-j-1 < 2:
                continue
            following = words[i+1]
            cell = (words[i][-2:], min(len(units), 5), j == 0, g,
                    i+2 == len(words), min(len(following), 4))
            events.append((row, i, cell, form, following[0]))
    return records, events


def hierarchy(cell, form):
    return (), (cell[0][-1], cell[4]), cell, (cell, form)


def count(events):
    table = defaultdict(Counter)
    for _, _, cell, form, u in events:
        for key in hierarchy(cell, form):
            table[key][u] += 1
    return table


def fit(events, audit):
    if audit:
        full = count(events)
        held = [count(e for e in events if e[0]["fold"] == fold) for fold in range(5)]
        return [{k: c-part.get(k, Counter()) for k, c in full.items()} for part in held]
    return [count(e for e in events if e[0]["fold"] != fold) for fold in range(5)]


def probabilities(table, cell, form, u, audit):
    counts = [table.get(k, {}) for k in hierarchy(cell, form)]
    sizes = [sum(c.values()) for c in counts]
    hits = [c.get(u, 0) for c in counts]
    ratio = Fraction if audit else lambda x, y: x/y
    p = ratio(2*hits[0]+1, 2*sizes[0]+len(base.ALPHABET))
    for n, y in zip(sizes[1:3], hits[1:3], strict=True):
        p = (y+8*p)/(n+8)
    return p, (hits[3]+8*p)/(sizes[3]+8)


def analyze(frame, audit, seed):
    records, events = prepare(frame, audit)
    tables = fit(events, audit)
    forms, total = defaultdict(list), Counter()
    groups, by_form = defaultdict(list), {form: defaultdict(list) for form in prior.FORMS}
    for row, i, cell, form, u in events:
        total[form] += 1
        table = tables[row["fold"]]
        sizes = [sum(table.get((cell, f), {}).values()) for f in prior.FORMS]
        item = [i, *cell, form, u, sizes]
        row.setdefault("targets", []).append(item)
        if min(sizes) < 3:
            continue
        baseline, conditioned = probabilities(table, cell, form, u, audit)
        gain = prior.inputs.log_ratio(conditioned, baseline, audit)
        item.append(gain)
        group = row["group"]
        groups[group].append(gain)
        by_form[form][group].append(gain)
        forms[form].append(group)
    coverage = {form: dict(targets=total[form], covered=len(forms[form]), groups=len(set(forms[form])))
                for form in prior.FORMS}
    support = dict(forms=coverage, covered=sum(map(len, groups.values())), groups=len(groups))
    passes = support["covered"] >= 60 and support["groups"] >= 12 and all(
        v["covered"] >= 20 and v["groups"] >= 8 for v in coverage.values())
    data = dict(records=records, support=support, passes=passes,
                excluded_lines=sum("excluded_words" in row for row in records))
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = sampler([dict(group=g, glyphs=len(values), gain_bits=prior.common.group_total(values))
                       for g, values in sorted(groups.items())], seed)["summary"]
    means = {form: sum(prior.common.group_total(v)/len(v) for v in records.values())/len(records)
             for form, records in by_form.items()}
    return data | dict(summary=summary, form_means=means)


def evaluate(read, phase, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.inputs.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, audit, 1438000+i)
    if not all(d["passes"] for d in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    stats = [d["summary"] for d in views.values()]
    if all(s["mean"] > .01 and s["low"] > 0 for s in stats):
        outcome = "CROSS_WORD_GAIN"
    elif all(s["mean"] < -.01 and s["high"] < 0 for s in stats):
        outcome = "BASE_GAIN"
    elif all(s["low"] >= -.02 and s["high"] <= .02 for s in stats):
        outcome = "SMALL_GAP"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def selfcheck(audit):
    words = ["kain qok", "ckhain ook", "ak o", "kakt in", "dain kain"]
    frame = [dict(source_index=i, locus=str(i), page=str(i), group=str(i), fold=int(i != 0), line=w)
             for i, w in enumerate(words)]
    _, events = prepare(frame, audit)
    assert [(i, form, u) for _, i, _, form, u in events] == [(0, "plain", "q"), (0, "wrapped", "o")]
    cell = events[0][2]
    assert cell == events[1][2] == ("in", 4, True, "k", True, 3)
    tables = fit(events, audit)
    table = tables[0]
    assert table.get((cell, "plain"), {}) == {} and table[cell, "wrapped"] == {"o": 1}
    sums = list(zip(*(probabilities(table, cell, "wrapped", u, audit) for u in base.ALPHABET), strict=True))
    assert all(abs(float(sum(d))-1) < 1e-12 for d in sums)
    b, f = probabilities(table, cell, "plain", "q", audit)
    assert abs(float(b-f)) < 1e-12


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: junction, terminal exclusion and held-fold smoothing checks passed")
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
            result = evaluate(read, phase, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "gallows junction forecast")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        views = {v: {k: val for k, val in d.items() if k not in ("records", "donor_sizes")}
                 for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       outputs={output: base.sha(output)}, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",
                   dict(error_type=type(error).__name__, error=str(error),
                        sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
