"""Test directional association transfer in native and historical text."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import io
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1339 as previous
from tools.E1344 import ROLES

base, prior = previous.base, previous.prior
archive, frames = previous.archive, previous.frames
cross, role, original = previous.cross, previous.role, previous.original
historical, reuse = previous.historical, previous.reuse
ALIGNMENT, RUNS, VIEWS = previous.ALIGNMENT, previous.RUNS, previous.VIEWS
REG = "data/metadata/E1345_registration.json"
OUT = "results/E1345"
OTHER = None
MATCH = 24


def events(rows, audit):
    for row in rows:
        words = row["words"]
        pairs = ((words[i-1], words[i]) for i in range(1, len(words))) if audit else zip(words, words[1:])
        for i, (p, w) in enumerate(pairs, 1):
            if len(w) < 2:
                continue
            idx = row["index"], i
            rank = sha256(f"{idx[0]}/{idx[1]}".encode("ascii")).digest(), idx
            stratum = min(len(w), 3), i == len(words)-1
            for r, (a, b) in zip(ROLES, ((p[-1], w[0]), (w[0], w[1])), strict=True):
                yield row["group"], row["fold"], r, stratum, a, b, rank


def fit(records, fold, audit):
    rows = [r for r in records if r[1] != fold]
    freq = Counter(g for r in rows for g in r[4:6])
    order = sorted(freq, key=lambda g: (-freq[g], g))[:18]
    if len(order) < 18:
        return {}, {}
    ranks = {g: i for i, g in enumerate(order, 1)}
    alphabet = [*order, OTHER]
    counts, entries = defaultdict(Counter), defaultdict(list)
    for _, _, role, stratum, a, b, index in rows:
        b = b if b in ranks else OTHER
        counts[role, stratum][b] += 1
        if a in ranks:
            entries[role, stratum, a].append((index, b))
    marginal = {k: {g: Fraction(2*c[g]+1, 2*c.total()+len(alphabet)) for g in alphabet}
                for k, c in counts.items()}
    table = {}
    for stratum, a in sorted({(k[1], k[2]) for k in entries}):
        cells = [entries.get((r, stratum, a), []) for r in ROLES]
        if min(map(len, cells)) < MATCH:
            continue
        raw_counts = [Counter(b for _, b in sorted(cell, key=lambda p: p[0])[:MATCH]) for cell in cells]
        for i, role in enumerate(ROLES):
            source = marginal[ROLES[1-i], stratum]
            recipient = marginal[role, stratum]
            if audit:
                tilt = {g: (raw_counts[1-i][g]/source[g]+20)/(MATCH+20) for g in alphabet}
            else:
                tilt = {g: (raw_counts[1-i][g]+20*source[g])/((MATCH+20)*source[g]) for g in alphabet}
            raw = {g: recipient[g]*tilt[g] for g in alphabet}
            z = sum(raw.values())
            transfer = {g: x/z for g, x in raw.items()}
            assert sum(transfer.values()) == 1 and min(transfer.values()) > 0
            table[role, stratum, a] = recipient, transfer
    return ranks, table


def select(rows, audit, budget):
    records = list(events(rows, audit))
    models = [fit(records, f, audit) for f in range(5)]
    cells = {r: defaultdict(list) for r in ROLES}
    eligible = Counter()
    for group, fold, role, stratum, a, b, _ in records:
        budget()
        eligible[role] += 1
        ranks, table = models[fold]
        key = role, stratum, a
        if key not in table:
            continue
        band = int(ranks[a]>6)
        marginal, transfer = table[key]
        b = b if b in ranks else OTHER
        cells[role][(*stratum, band)].append((group, marginal[b], transfer[b]))
    return cells, dict(eligible)


def support(cells, totals):
    keys = sorted(k for k in set.intersection(*(set(c) for c in cells.values()))
                  if all(len(c[k]) >= 5 for c in cells.values()))
    counts = {}
    for key, rows in cells.items():
        v, r = key
        n = sum(len(rows[k]) for k in keys)
        groups = len({g for k in keys for g, _, _ in rows[k]})
        counts[key] = dict(eligible=totals[v].get(r, 0), fitting_supported=sum(map(len, rows.values())),
                           matched=n, groups=groups, passes=len(keys)>=3 and n>=100 and groups>=15)
    return keys, counts


def aggregate(rows, keys):
    values = defaultdict(lambda: [[], []])
    for k in keys:
        w = 1/len(rows[k])
        for group, marginal, transfer in rows[k]:
            values[group][0].append(w*log2(float(transfer/marginal)))
            values[group][1].append(w)
    assert abs(fsum(w for _, ws in values.values() for w in ws)-len(keys)) < 1e-10
    return {g: dict(observed=fsum(gains), expected=0., weight=fsum(ws), targets=len(ws))
            for g, (gains, ws) in sorted(values.items())}


def decide(summary):
    if not summary:
        return "UNASSESSABLE_COMMON_TRANSFER"
    def directional(v):
        space, inside = [summary[v][r] for r in ROLES]
        return space["mean"]<-.02 and space["high"]<0 and inside["mean"]>.02 and inside["low"]>0
    if not all(directional(v) for v in reuse.VIEWS):
        return "NATIVE_DIRECTIONAL_GATE_MISSED"
    if all(directional(v) for v in historical.FORMS):
        return "DIRECTIONAL_PATTERN_IN_KNOWN_WRITING"
    if all(summary[v][r]["low"]>=-.02 and summary[v][r]["high"]<=.02
           for v in historical.FORMS for r in ROLES):
        return "HISTORICAL_TRANSFER_WITHIN_ZERO_MARGIN"
    return "UNRESOLVED"


def run(audit, read, split, folds, budget):
    observations = {v: json.loads(read(role.FRAME[v])) for v in reuse.VIEWS}
    for v, lines in observations.items():
        info = frames.validate_frame(lines, split, folds, base.ALPHABET)
        assert (info["lines"], info["groups"]) == role.EXPECTED[v][:2]
    pairs, matching = cross.match(*(observations[v] for v in reuse.VIEWS), audit)
    assert (len(pairs), matching["support"]["groups"]) == (679, 43)
    hrows, history = historical.paired_runs(io.BytesIO(read(ALIGNMENT)), io.BytesIO(read(RUNS)), audit, budget, True)
    rows = {v: [dict(group=p[i]["group"], fold=p[i]["fold"], index=p[i]["source_index"],
                    words=p[i]["line"].split(" ")[1:]) for p in pairs] for i, v in enumerate(reuse.VIEWS)}
    eligible = [(j,r) for j,r in enumerate(hrows) if all(len(w)<=65 for form in historical.FORMS for w in r["forms"][form])]
    rows.update({v: [dict(group=r["group"], fold=r["fold"], index=j, words=r["forms"][v][1:]) for j,r in eligible]
                 for v in historical.FORMS})
    cells, counts = {}, {}
    for v, rec in rows.items():
        roles, counts[v] = select(rec, audit, budget)
        cells.update({(v,r): c for r,c in roles.items()})
    keys, readiness = support(cells, counts)
    report_support = {v: {r: readiness[v,r] for r in ROLES} for v in VIEWS}
    summary, groups, comparisons = {}, {}, {}
    if all(c["passes"] for c in readiness.values()):
        groups = {v: {r:aggregate(cells[v,r], keys) for r in ROLES} for v in VIEWS}
        resampled = [previous.paired({v+"/"+r:groups[v][r] for v in forms for r in ROLES},1345000+i,audit)
                     for i, forms in enumerate((reuse.VIEWS,historical.FORMS))]
        estimates = resampled[0]["summaries"] | resampled[1]["summaries"]
        summary = {v: {r: estimates[v+"/"+r] for r in ROLES} for v in VIEWS}
        q = original.train.prior.oracle.quantile if audit else previous.np.quantile
        for r in ROLES:
            draw_sets = [p["draws"][v+"/"+r] for p, forms in zip(resampled,(reuse.VIEWS,historical.FORMS))
                         for v in forms]
            ds = [(a+b-c-d)/2 for a,b,c,d in zip(*draw_sets,strict=True)]
            a,b,c,d = [summary[v][r]["mean"] for v in VIEWS]
            comparisons[r] = dict(mean=(a+b-c-d)/2,low=float(q(ds,.025)),high=float(q(ds,.975)),draws=ds)
    return dict(outcome=decide(summary),summaries=summary,support=report_support,views=groups,comparisons=comparisons,
                cells=[dict(length=k[0],end=k[1],band=k[2],
                            counts={v:{r:len(cells[v,r][k]) for r in ROLES} for v in VIEWS}) for k in keys],
                history=dict(statuses=history["statuses"],original_pages=history["original_pages"],
                             original_runs=len(hrows),admitted_runs=len(eligible)))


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
            base.near(result,saved,'historical role transfer')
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
