"""Predict grouping reduction on TRAIN at fixed literal length and line position."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1402 as matched

model, base, archive = matched.model, matched.base, matched.archive
OUT = "results/E1403"
REG = "data/metadata/E1403_registration.json"
CAP = matched.CAP
METRICS = ("own_common", "own_other")


def role(index, words):
    for position, label in ((0, "FIRST"), (1, "SECOND"), (words-1, "LAST"), (words-2, "PENULTIMATE")):
        if index == position:
            return label
    return "OTHER"


def support_size(length):
    return length - (length+2)//3 + 1


def prepare(numeric, old, audit):
    (literal, lp), (_, gp) = matched.prepare(numeric, old, audit)
    events = []
    group_sets = defaultdict(set)
    cohort_words = Counter()
    for (row, lengths), (grow, grouped) in zip(lp, gp, strict=True):
        assert all(row[k] == grow[k] for k in (*matched.IDENTITY, "label", "words"))
        reductions = [a-b for a, b in zip(lengths, grouped, strict=True)]
        assert all(0 <= d < support_size(n) for n, d in zip(lengths, reductions, strict=True))
        row.update(lengths=lengths, reductions=reductions)
        for i, (n, d) in enumerate(zip(lengths, reductions, strict=True)):
            if n >= 2:
                events.append((row, i, (n, role(i, len(lengths))), d))
                cohort_words[row["label"]] += 1
                group_sets[row["label"]].add(row["group"])
    info = {label: dict(words=cohort_words[label], groups=len(group_sets[label])) for label in model.LABELS}
    folds = sorted({row["fold"] for row, _, _, _ in events})
    passed = literal["support"]["passes"] and folds == list(range(5))
    passed = passed and all(v["words"] >= 500 and v["groups"] >= 12 for v in info.values())
    return literal | dict(word_support=info, scored_folds=folds, passes=passed), events


def count(events):
    totals, outcomes = Counter(), Counter()
    for row, _, cell, d in events:
        key = (row["label"], cell)
        totals[key] += 1
        outcomes[key, d] += 1
    return totals, outcomes


def fitting(events, fold, audit, combined):
    if audit:
        held = count(e for e in events if e[0]["fold"] == fold)
        return tuple(full - query for full, query in zip(combined, held, strict=True))
    return count(e for e in events if e[0]["fold"] != fold)


def probabilities(table, cell, outcome, labels):
    totals, outcomes = table
    den = 2*sum(totals[label, cell] for label in labels) + support_size(cell[0])
    num = 2*sum(outcomes[(label, cell), outcome] for label in labels) + 1
    assert 0 < num <= den
    return num, den


def difference(own, rival, audit):
    if audit:
        ratio = Fraction(own[0]*rival[1], own[1]*rival[0])
        return model.tied(log2(ratio.numerator) - log2(ratio.denominator))
    return model.tied(log2(own[0]/own[1]) - log2(rival[0]/rival[1]))


def score(data, events, audit, seed, budget):
    groups, group_labels = defaultdict(list), {}
    combined = count(events) if audit else None
    for fold in range(5):
        budget()
        table = fitting(events, fold, audit, combined)
        for row, index, cell, reduction in events:
            if row["fold"] != fold:
                continue
            label, group = row["label"], row["group"]
            other = "B" if label == "A" else "A"
            own, common, swapped = [probabilities(table, cell, reduction, labels)
                                    for labels in ((label,), model.LABELS, (other,))]
            a, b = [difference(own, rival, audit) for rival in (common, swapped)]
            row.setdefault("scores", []).append([index, a, b])
            groups[group].append((a, b, reduction))
            group_labels[group] = label
    assert sum(map(len, groups.values())) == len(events)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    ledgers = {g: dict(words=len(rows), totals=[fsum(row[i] for row in rows) for i in range(3)])
               for g, rows in sorted(groups.items())}
    summaries = {m: sampler([dict(group=g, glyphs=r["words"], gain_bits=r["totals"][i])
                             for g, r in ledgers.items()], seed)["summary"]
                 for i, m in enumerate(METRICS)}
    cohort = {}
    for label in model.LABELS:
        rows = [r for g, r in ledgers.items() if group_labels[g] == label]
        cohort[label] = {m: fsum(r["totals"][i]/r["words"] for r in rows)/len(rows)
                         for i, m in enumerate((*METRICS, "observed_reduction"))}
    return data | dict(summaries=summaries, cohort_means=cohort, group_scores=ledgers)


def evaluate(numeric, old, audit, budget):
    prepared = {v: prepare(numeric["views"][v], old["views"][v], audit) for v in base.VIEWS}
    if not all(d["passes"] for d, _ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: d for v, (d, _) in prepared.items()})
    views = {v: score(d, e, audit, 1403000+i, budget) for i, (v, (d, e)) in enumerate(prepared.items())}
    return dict(outcome=model.decision([d["summaries"] for d in views.values()]), views=views)


def selfcheck(audit):
    assert [role(i, 3) for i in range(3)] == ["FIRST", "SECOND", "LAST"]
    assert [role(i, 5) for i in range(5)] == ["FIRST", "SECOND", "OTHER", "PENULTIMATE", "LAST"]
    assert [support_size(n) for n in range(1, 8)] == [1, 2, 3, 3, 4, 5, 5]
    identity = dict(source_index=1, locus="x", page="p", group="g", fold=0)
    numeric = {rep: dict(lines=[identity | dict(lengths=ns)])
               for rep, ns in (("literal", [1, 2, 3]), ("grouped", [1, 2, 1]))}
    old = {rep: dict(records=[identity | dict(label="A", status="ELIGIBLE", words=3, glyphs=n)])
           for rep, n in (("literal", 6), ("grouped", 4))}
    _, paired = prepare(numeric, old, audit)
    assert [(cell, d) for _, _, cell, d in paired] == [((2, "SECOND"), 0), ((3, "LAST"), 2)]
    cell = (3, "FIRST")
    events = [(dict(label=label, fold=fold), 0, cell, d)
              for label, fold, d in (("A", 0, 0), ("A", 1, 2), ("B", 1, 0))]
    table = fitting(events, 0, audit, count(events))
    for labels in (("A",), ("B",), model.LABELS):
        assert sum(Fraction(*probabilities(table, cell, d, labels)) for d in range(3)) == 1
    assert probabilities(table, cell, 0, ("A",)) == (1, 5)
    assert difference(probabilities(table, cell, 2, ("A",)), probabilities(table, cell, 2, ("B",)), audit) > 0


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == matched.sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: positions, normalization, outcome support and fold isolation verified")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []

    def budget():
        assert time.monotonic() - start < 90

    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                budget()
                assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path, digest=allowed[path])) + "\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path, allowed[path], cap=CAP))

            result = evaluate(read(f"results/E1397/{phase}.json.gz"),
                              read(f"results/E1401/{phase}.json.gz"), audit, budget)
        assert set(consumed) == set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "grouping reduction forecasts")
        budget()
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "word_support", "scored_folds",
                                          "summaries", "cohort_means") if k in d}
                     for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       views=summaries, outputs={output: base.sha(output)},
                       sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
