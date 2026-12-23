"""Compare exact-repeat residuals at two distances on the same targets."""

from collections import defaultdict
import io
import json
from math import exp, fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1339 as previous

base, prior = previous.base, previous.prior
archive, frames = previous.archive, previous.frames
cross, role, original = previous.cross, previous.role, previous.original
historical, reuse = previous.historical, previous.reuse
ALIGNMENT, RUNS, VIEWS = previous.ALIGNMENT, previous.RUNS, previous.VIEWS
REG = "data/metadata/E1340_registration.json"
OUT = "results/E1340"
ENDPOINTS = ("near", "far", "near_minus_far")


def select(rows, audit, budget):
    models = prior.train(rows, audit)
    cells = defaultdict(list)
    triples = equal_length = equal_donors = 0
    for row in rows:
        budget()
        words = row["words"]
        table = models[row["fold"]]
        opportunities = ((words[i-2], words[i-1], words[i]) for i in range(2, len(words))) if audit else zip(words, words[1:], words[2:])
        for far, near, target in opportunities:
            triples += 1
            if len(far) != len(near) or len(near) != len(target):
                continue
            equal_length += 1
            if far == near:
                equal_donors += 1
                continue
            context = near[-1]
            if audit:
                p_near, p_far = [float(prior.exact_mass([w], context, table)) for w in (near, far)]
            else:
                p_near, p_far = [exp(prior.word_log(w, context, table, False)) for w in (near, far)]
            assert p_near + p_far <= 1 + 1e-9
            key = prior.cell_key(len(target), 1, (p_near + p_far) / 2,
                                 lambda: prior.exact_mass([near, far], context, table) / 2)
            cells[key].append((row["group"], int(near == target), p_near, int(far == target), p_far))
    assert sum(map(len, cells.values())) == equal_length - equal_donors
    eligible = [row for cell in cells.values() for row in cell]
    return cells, dict(triples=triples, equal_length=equal_length, equal_donors=equal_donors,
                       observed_near=sum(r[1] for r in eligible), expected_near=fsum(r[2] for r in eligible),
                       observed_far=sum(r[3] for r in eligible), expected_far=fsum(r[4] for r in eligible))


def support(cells):
    keys = sorted(k for k in set.intersection(*(set(c) for c in cells.values()))
                  if all(len(c[k]) >= 5 for c in cells.values()))
    readiness = {}
    for view, cell in cells.items():
        targets = sum(len(cell[k]) for k in keys)
        groups = len({r[0] for k in keys for r in cell[k]})
        readiness[view] = dict(targets=targets, groups=groups,
                               unmatched=sum(map(len, cell.values())) - targets,
                               passes=len(keys) >= 4 and targets >= 100 and groups >= 15)
    return keys, readiness


def aggregate(cells, keys):
    near, far = [{k: [(r[0], r[i], r[i+1]) for r in cells[k]] for k in keys} for i in (1, 3)]
    delta = {k: [(g, o1-o2, p1-p2) for g, o1, p1, o2, p2 in cells[k]] for k in keys}
    return {name: previous.aggregate(c, keys)
            for name, c in zip(ENDPOINTS, (near, far, delta), strict=True)}


def decide(summaries):
    if not summaries:
        return "UNASSESSABLE_LAG_OVERLAP"

    def shortfall(x):
        return x["mean"] > .01 and x["low"] > 0

    def near_zero(x):
        return x["low"] >= -.01 and x["high"] <= .01

    if all(near_zero(summaries[e][v]) for e in ("near", "far") for v in historical.FORMS):
        if all(shortfall(summaries["near"][v]) for v in reuse.VIEWS):
            if all(shortfall(summaries["far"][v]) for v in reuse.VIEWS):
                return "HISTORICAL_CONTRAST_EXTENDS_TWO_BACK"
            if all(near_zero(summaries["far"][v]) and shortfall(summaries["near_minus_far"][v])
                   for v in reuse.VIEWS):
                return "ADJACENCY_SPECIFIC_HISTORICAL_CONTRAST"
    return "UNRESOLVED"


def run(audit, read, split, folds, budget):
    observations = {v: json.loads(read(role.FRAME[v])) for v in reuse.VIEWS}
    for v, lines in observations.items():
        info = frames.validate_frame(lines, split, folds, base.ALPHABET)
        assert (info["lines"], info["groups"]) == role.EXPECTED[v][:2]
    pairs, matching = cross.match(*(observations[v] for v in reuse.VIEWS), audit)
    assert (len(pairs), matching["support"]["groups"]) == (679, 43)
    hrows, history = historical.paired_runs(io.BytesIO(read(ALIGNMENT)), io.BytesIO(read(RUNS)), audit, budget, True)
    rows = {v: [dict(group=p[i]["group"], fold=p[i]["fold"], words=p[i]["line"].split(" ")[1:])
                for p in pairs] for i, v in enumerate(reuse.VIEWS)}
    eligible = [r for r in hrows if all(len(w) <= 65 for form in historical.FORMS for w in r["forms"][form])]
    rows.update({v: [dict(group=r["group"], fold=r["fold"], words=r["forms"][v][1:]) for r in eligible]
                 for v in historical.FORMS})
    cells, counts = {}, {}
    for v, records in rows.items():
        cells[v], counts[v] = select(records, audit, budget)
    keys, readiness = support(cells)
    for v, r in readiness.items():
        r.update(counts[v])
    summaries, views, comparisons = {}, {}, {}
    if all(x["passes"] for x in readiness.values()):
        views = {v: aggregate(cells[v], keys) for v in VIEWS}
        resamples = {}
        for i, forms in enumerate((reuse.VIEWS, historical.FORMS)):
            resamples[i] = {e: previous.paired({v: views[v][e] for v in forms}, 1340000+i, audit)
                            for e in ENDPOINTS}
            assert all(resamples[i][e]["indices"] == resamples[i]["near"]["indices"] for e in ENDPOINTS)
        quantile = original.train.prior.oracle.quantile if audit else previous.np.quantile
        for e in ENDPOINTS:
            native, known = [resamples[i][e] for i in range(2)]
            summaries[e] = native["summaries"] | known["summaries"]
            a, b = [list(zip(*p["draws"].values(), strict=True)) for p in (native, known)]
            ds = [(fsum(x)-fsum(y))/2 for x, y in zip(a, b, strict=True)]
            mean = (fsum(r["mean"] for r in native["summaries"].values()) -
                    fsum(r["mean"] for r in known["summaries"].values())) / 2
            comparisons[e] = dict(mean=mean, low=float(quantile(ds, .025)), high=float(quantile(ds, .975)),
                                  draws=ds, native=native, known=known)
        for v in VIEWS:
            n, f, delta = (summaries[e][v]["mean"] for e in ENDPOINTS)
            assert abs(n-f-delta) < 1e-12
        for i, forms in enumerate((reuse.VIEWS, historical.FORMS)):
            for v in forms:
                n, f, delta = (resamples[i][e]["draws"][v] for e in ENDPOINTS)
                assert all(abs(x-y-z) < 1e-12 for x, y, z in zip(n, f, delta, strict=True))
    return dict(outcome=decide(summaries), summaries=summaries, support=readiness, views=views,
                cells=[dict(length=k[0], mass_bin=k[2], counts={v:len(c[k]) for v,c in cells.items()}) for k in keys],
                comparisons=comparisons, history=dict(statuses=history["statuses"], original_pages=history["original_pages"],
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
            base.near(result,saved,'historical matched repeat lags')
        output = f'{OUT}/{phase}.json.gz'
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size<=32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries=result['summaries'], support=result['support'],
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
