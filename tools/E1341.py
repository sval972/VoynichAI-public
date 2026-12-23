"""Score a fixed endpoint exchange and direct spelling at supplied lengths."""

from collections import Counter, defaultdict
from fractions import Fraction
import io
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1340 as previous

base, prior = previous.base, previous.prior
archive, frames = previous.archive, previous.frames
cross, role, original = previous.cross, previous.role, previous.original
historical, reuse = previous.historical, previous.reuse
ALIGNMENT, RUNS, VIEWS = previous.ALIGNMENT, previous.RUNS, previous.VIEWS
REG = "data/metadata/E1341_registration.json"
OUT = "results/E1341"


def exchange(words, audit):
    eligible = [len(a) >= 3 and len(b) >= 3 for a, b in zip(words, words[1:])]
    if audit:
        changed = [
            (words[i-1][-1] if i and eligible[i-1] else w[0]) + w[1:-1] +
            (words[i+1][0] if i < len(eligible) and eligible[i] else w[-1])
            if len(w) >= 3 else w for i, w in enumerate(words)
        ]
    else:
        changed = [list(w) for w in words]
        for i, use in enumerate(eligible):
            if use:
                changed[i][-1], changed[i+1][0] = changed[i+1][0], changed[i][-1]
        changed = ["".join(w) for w in changed]
    swaps = sum(use and a[-1] != b[0] for use, a, b in zip(eligible, words, words[1:]))
    return changed, sum(eligible), swaps


def events(words):
    previous = None
    for word in words:
        yield "start", previous, word[0]
        for i, (a, b) in enumerate(zip(word, word[1:]), 1):
            yield (i == 1, i == len(word)-1), a, b
        previous = word[-1]


def train(rows, audit):
    counts = [Counter() for _ in range(5)]
    for r in rows:
        counts[r["fold"]].update(events(r["words"]))
    if audit:
        all_counts = sum(counts, Counter())
        return [prior.model(all_counts-held) for held in counts]
    return [prior.model(sum((c for i, c in enumerate(counts) if i != f), Counter()))
            for f in range(5)]


def loss(words, tables, audit):
    counts, totals, alphabet = tables
    terms = []
    for kind, a, b in events(words):
        den = 2*totals[kind, a] + len(alphabet) + 1
        if b not in alphabet:
            den *= prior.SCALARS-len(alphabet)
        num = 2*counts[kind, a, b]+1
        terms.append(-log2(float(Fraction(num, den))) if audit else log2(den)-log2(num))
    return fsum(terms)


def score(rows, audit, budget):
    transformed = []
    by_group = defaultdict(Counter)
    gains = defaultdict(list)
    for row in rows:
        budget()
        words = row["words"]
        new, eligible, changed = exchange(words, audit)
        assert exchange(new, not audit)[0] == words
        transformed.append(dict(row, words=new))
        by_group[row["group"]].update(
            lines=1, glyphs=sum(map(len, words)), eligible=eligible, changed=changed,
            repeats_direct=sum(a == b for a, b in zip(words, words[1:])),
            repeats_exchanged=sum(a == b for a, b in zip(new, new[1:])))
    direct, swapped = [train(r, audit) for r in (rows, transformed)]
    for row, other in zip(rows, transformed, strict=True):
        f = row["fold"]
        gains[row["group"]].append(loss(row["words"], direct[f], audit) -
                                   loss(other["words"], swapped[f], audit))
    return {g: dict(d, gain_bits=fsum(gains[g])) for g, d in sorted(by_group.items()) if d["glyphs"]}


def summarize(grouped, seed, audit):
    names = sorted(set.union(*(set(g) for g in grouped.values())))
    n = len(names)
    indices = np.random.Generator(np.random.PCG64(seed)).integers(0, n, size=(2000, n))
    output = {}
    for view, groups in grouped.items():
        means = [groups[g]["gain_bits"]/groups[g]["glyphs"] if g in groups else None for g in names]
        if audit:
            draws = [fsum(means[i] for i in row if means[i] is not None) /
                     sum(means[i] is not None for i in row) for row in indices.tolist()]
            quantile = original.train.prior.oracle.quantile
        else:
            draws = np.nanmean(np.array([x if x is not None else np.nan for x in means])[indices], axis=1)
            quantile = np.quantile
        output[view] = dict(mean=fsum(x for x in means if x is not None)/len(groups),
                            low=float(quantile(draws, .025)), high=float(quantile(draws, .975)),
                            draws=list(draws))
    return output


def decide(summaries):
    if not summaries:
        return "UNASSESSABLE_EXCHANGE_GEOMETRY"
    def direct(r):
        return r["mean"] < -.02 and r["high"] < 0
    def swap(r):
        return r["mean"] > .02 and r["low"] > 0
    if not all(direct(summaries[v]) for v in historical.FORMS):
        return "HISTORICAL_ORIENTATION_GATE_MISSED"
    if all(direct(summaries[v]) for v in reuse.VIEWS):
        return "DIRECT_SPELLING_PREFERRED"
    if all(swap(summaries[v]) for v in reuse.VIEWS):
        return "BOUNDARY_EXCHANGE_PREFERRED"
    return "UNRESOLVED"


def run(audit, read, split, folds, budget):
    observations = {v: json.loads(read(role.FRAME[v])) for v in reuse.VIEWS}
    for v, lines in observations.items():
        s = frames.validate_frame(lines, split, folds, base.ALPHABET)
        assert (s["lines"], s["groups"]) == role.EXPECTED[v][:2]
    pairs, matching = cross.match(*(observations[v] for v in reuse.VIEWS), audit)
    assert (len(pairs), matching["support"]["groups"]) == (679, 43)
    hrows, history = historical.paired_runs(io.BytesIO(read(ALIGNMENT)), io.BytesIO(read(RUNS)), audit, budget, True)
    rows = {v: [dict(group=p[i]["group"], fold=p[i]["fold"], words=p[i]["line"].split(" ")[1:])
                for p in pairs] for i, v in enumerate(reuse.VIEWS)}
    eligible = [r for r in hrows if all(len(w) <= 65 for form in historical.FORMS for w in r["forms"][form])]
    rows.update({v: [dict(group=r["group"], fold=r["fold"], words=r["forms"][v][1:]) for r in eligible]
                 for v in historical.FORMS})
    groups = {v: score(r, audit, budget) for v, r in rows.items()}
    support = {}
    for v, g in groups.items():
        support[v] = {k: sum(row[k] for row in g.values())
                      for k in ("glyphs", "eligible", "changed", "repeats_direct", "repeats_exchanged")}
        support[v].update(lines=len(rows[v]), groups=len(g),
                          empty_rows=sum(not r["words"] for r in rows[v]),
                          changed_groups=sum(r["changed"] > 0 for r in g.values()))
        support[v]["passes"] = support[v]["changed"] >= 100 and support[v]["changed_groups"] >= 20
    summaries = {}
    if all(s["passes"] for s in support.values()):
        for i, forms in enumerate((reuse.VIEWS, historical.FORMS)):
            summaries.update(summarize({v: groups[v] for v in forms}, 1341000+i, audit))
    return dict(outcome=decide(summaries), summaries=summaries, support=support, groups=groups,
                history=dict(statuses=history["statuses"], original_pages=history["original_pages"],
                             original_runs=len(hrows), admitted_runs=len(eligible)))


def main(audit, preflight):
    phase = 'auditor' if audit else 'producer'
    reg = base.load(REG)
    assert reg['passes_per_file']==dict(producer=1,auditor=1)
    assert set(reg['sources'])=={*role.FRAME.values(),ALIGNMENT,RUNS}
    assert all(reg['sources'][p]==frames.SOURCES[p] for p in role.FRAME.values())
    assert all(reg['sources'][p]==h for p,h in historical.SOURCES.items())
    sources=reg['sources']
    for path,digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/','tools/','experiments/','src/','logs/','tests/'))
        assert base.sha(path)==digest, path
    if preflight:
        print(f'{phase}: four exact native and historical derived inputs bound')
        return
    base.write(f'{OUT}/{phase}_started.json', dict(sources=sources,one_pass_each=True))
    start = time.monotonic()
    deadline = start+300
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()<deadline

    def read(path):
        budget()
        assert path in sources and path not in consumed
        name = 'alignment' if path==ALIGNMENT else 'runs' if path==RUNS else Path(path).parent.name
        base.write(f'{OUT}/{phase}/{name}_source_started.json', dict(path=path,digest=sources[path]))
        consumed.append(path)
        return archive.read_once(path,sources[path],cap=192*1024**2)

    try:
        saved = None
        if audit:
            producer = f'{OUT}/producer.json.gz'
            receipt = base.load(f'{OUT}/producer_complete.json')
            assert receipt['status']=='COMPLETE'
            saved = json.loads(archive.read_once(producer,receipt['outputs'][producer]))
        split = base.load(original.scope.SPLIT)
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit,read,split,folds,budget)
        assert set(consumed)==set(sources)
        if audit:
            base.near(result,saved,'direct and exchanged boundary scores')
        output = f'{OUT}/{phase}.json.gz'
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size<=32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries={v:{k:r[k] for k in ('mean','low','high')} for v,r in result['summaries'].items()}, support=result['support'],
                       outputs=outputs, sources_consumed=consumed,
                       unused_passes_retired=sorted(set(sources)-set(consumed)), seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json',receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,
                   error=str(error),outputs=outputs,sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
