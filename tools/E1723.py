"""Test cross-Currier transfer of a clock at matched exact width."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1722 as width

whole, familiar, base = width.whole, width.familiar, width.base
page, edits, aligned, encode = width.page, width.edits, width.aligned, width.encode
META = 'results/E1142/v1/metadata_frame.json'
SOURCE = width.SOURCE | {META: 'ffda77b23b38d7e12283004325f73e49f9bec8b07fb2493285919c8a215ad0a0'}
OUT = 'results/E1723'
REG = 'data/metadata/E1723_registration.json'
PROTOCOL = 'experiments/E1723_CURRIER_CLOCK_TRANSFER_PROTOCOL.md'
CODE = 'tools/E1723.py'
LABELS = ('A', 'B')
MODES = ('BASE', 'COMMON', 'OWN', 'OTHER')
CONTRASTS = ((1,0), (2,0), (3,0), (2,1), (2,3))


def annotate(view, entries, meta):
    source = view.split('_')[0]
    assert meta['passes'] is True
    joins = {r['locus']: r for r in meta['joins'] if r['view'] == view}
    assert set(joins) == set(entries)
    assert len(joins) == len({r['source_index'] for r in joins.values()}) == sum(r['view'] == view for r in meta['joins'])
    labels = {}
    for locus, row in entries.items():
        record = joins[locus]
        assert all(record[k] == row[k] for k in ('page', 'group', 'fold'))
        group = row['group']
        if group not in labels:
            label = meta['teachers'][source][group]
            identity = meta['classification'][f'{source}:{group}']
            assert (identity['source'], identity['group'], identity['teacher']) == (source, group, label)
            if label in LABELS:
                assert identity['reason'] == 'ALL_KNOWN_SAME' and identity['L_codes'] == [label]
                assert identity['L_states'] == {'known': identity['records']}
            else:
                assert label is None and identity['reason'] == 'UNKNOWN_OR_MIXED'
            labels[group] = label or 'UNCLASSIFIED'
    return labels, sha256(encode(sorted((l,r['source_index']) for l,r in joins.items()))).hexdigest()


def support(rows):
    known = [r for r in rows if r['label'] in LABELS]
    folds = sorted({r['fold'] for r in rows})
    typed = {label: [r for r in known if r['label'] == label and r['kind']] for label in LABELS}
    def summary(rs):
        return dict(words=len(rs), groups=len({r['group'] for r in rs}), folds=len({r['fold'] for r in rs}))
    totals = {label: summary(rs) for label,rs in typed.items()}
    fitting = {str(f): {label: summary([r for r in rs if r['fold'] != f]) for label,rs in typed.items()}
               for f in folds}
    full = summary(known)
    passed = (full['words'] >= 500 and full['groups'] >= 20
              and all(z['words'] >= 100 and z['groups'] >= 8 for z in totals.values())
              and all(z['words'] >= 50 and z['groups'] >= 5 and z['folds'] >= 3 for q in fitting.values() for z in q.values()))
    return dict(known=full, typed=totals, fitting=fitting, passes=passed)


def clocks(rows, audit):
    by_group = defaultdict(Counter)
    for r in rows:
        if r['kind'] and r['label'] in LABELS:
            by_group[r['label'], r['group']][r['kind'][1]] += 1
    out = {}
    for label in LABELS:
        counts = [h for (l,_),h in sorted(by_group.items()) if l == label]
        lengths = sorted(set().union(*(set(h) for h in counts)))
        out[label] = {k: fsum(h[k]/h.total() for h in counts)/len(counts) for k in lengths}
    both = {k: (out['A'].get(k, 0.)+out['B'].get(k, 0.))/2 for k in sorted(set(out['A']) | set(out['B']))}
    assert all(abs(fsum(h.values())-1.) < 1e-12 for h in (*out.values(), both))
    params = {k: width.prior.best_model(h, 'CLOCK', audit) for k,h in (out | {'COMMON':both}).items()}
    return params, out


def fit(rows, cap, audit, budget):
    eta, nested = whole.fit_eta(rows, audit, budget)
    specs = {r: width.swap.initialize(s) for r,s in whole.word_model(rows, audit, True).items()}
    stock = sorted({r['word']: r['kind'] for r in rows}.items())
    pi = familiar.calibration(rows, specs, eta, audit, budget)
    params, hist = clocks(rows, audit)
    configs, common_base = {}, None
    for theta in sorted(set(params.values())):
        cells = {r: familiar.fit_cells(s, theta, stock, audit) for r,s in specs.items()}
        widths = {r: width.width_law(s, theta, [w for w,_ in stock], cells[r], pi[r], cap, audit) for r,s in specs.items()}
        if common_base is None:
            common_base = {r: v[0] for r,v in widths.items()}
        else:
            assert all(np.array_equal(common_base[r], v[0]) for r,v in widths.items())
        configs[theta] = dict(base=specs, clock=theta, cells=cells, calibration=pi,
                              stock={w for w,_ in stock}, widths=widths)
    return dict(eta=eta, params=params, configs=configs), dict(eta=eta, nested=nested, params=params,
                group_balanced_histograms={k:{str(n):v for n,v in h.items()} for k,h in hist.items()})


def draw_summary(strata, seed, audit):
    groups = [[q for _,q in sorted(s.items())] for s in strata.values() if s]
    n = sum(map(len, groups))
    if not n:
        return {}
    rng = Random(seed)
    flat = [q for g in groups for q in g]
    samples = [[group[rng.randrange(len(group))] for group in groups for _ in group]
               for _ in range(2000)]
    centers = np.array([q[1] for q in flat])
    result = {}
    for j,(m,b) in enumerate(CONTRASTS):
        name = MODES[m]+'-'+MODES[b]
        if not np.isfinite(centers[:,j]).all():
            continue
        result[name] = {}
        for t,term in enumerate(width.TERMS):
            draws = sorted(fsum(q[1][j][t] for q in draw)/n if audit else sum(q[1][j][t] for q in draw)/n for draw in samples)
            result[name][term] = dict(mean=fsum(centers[:,j,t])/n, low=draws[50], high=draws[1949],
                pooled=fsum(q[0]*q[1][j][t] for q in flat)/sum(q[0] for q in flat))
    return result


def score(rows, fits, seed, audit, budget):
    past, words, sizes = Counter(), defaultdict(Counter), defaultdict(Counter)
    groups, ledger = defaultdict(list), []
    for i,row in enumerate(rows):
        if i%200 == 0:
            budget()
        p, role, w, label = (row[k] for k in ('page','role','word','label'))
        n = len(w)
        f = fits[row['fold']]
        common = f['params']['COMMON']
        ids = [common, common, f['params'].get(label), f['params'].get('B' if label == 'A' else 'A') if label in LABELS else None]
        eta = f['eta'] if past[p] else 0.
        cp = eta*words[p][w]/past[p] if past[p] else 0.
        cl = eta*sizes[p][n]/past[p] if past[p] else 0.
        terms = []
        for j,theta in enumerate(ids):
            if theta is None:
                terms.append(None)
                continue
            spec = f['configs'][theta]
            raw,_ = familiar.probabilities(spec, row, audit)
            law = int(j > 0)
            prob = (1-eta)*raw[2+law]+cp
            length = (1-eta)*spec['widths'][role][law,n]+cl
            assert 0 < prob <= length+1e-12
            terms.append((log2(prob), log2(length), log2(prob/length)))
        deltas = [None if terms[m] is None or terms[b] is None else tuple(a-b for a,b in zip(terms[m],terms[b],strict=True))
                  for m,b in CONTRASTS]
        for d in deltas:
            assert d is None or abs(d[0]-d[1]-d[2]) < 1e-12
        groups[label,row['group']].append(deltas)
        ledger.append(dict(locus=row['locus'], index=row['i'], group=row['group'], label=label, width=n,
                           word_sha=edits.word_hash(w), gains=deltas))
        past[p] += 1
        words[p][w] += 1
        sizes[p][n] += 1
    values = defaultdict(dict)
    for (label,g),d in sorted(groups.items()):
        values[label][g] = (len(d), [[fsum(x[j][t] for x in d)/len(d) for t in range(3)]
                                    if d[0][j] is not None else [np.nan]*3 for j in range(len(CONTRASTS))])
    panels = {'KNOWN': {l: values[l] for l in LABELS}} | {l:{l: values[l]} for l in (*LABELS,'UNCLASSIFIED')}
    forecasts = {k: draw_summary(s, seed+i, audit) for i,(k,s) in enumerate(panels.items())}
    return forecasts, ledger


def decision(views):
    if not all(r['support']['passes'] for r in views.values()):
        return 'UNASSESSABLE'
    def gain(r, name, panel='KNOWN'):
        return r['forecasts'][panel][name]['conditional']
    def wins(r, name, margin, panel='KNOWN'):
        q = gain(r, name, panel)
        return q['mean'] > margin and q['low'] > 1e-10
    if all(wins(r, x, .01) for r in views.values() for x in ('OWN-COMMON','OWN-OTHER')):
        return 'COHORT_SPECIFIC_CLOCK'
    if all(all(wins(r,x,.03) for x in ('COMMON-BASE','OTHER-BASE'))
           and all(wins(r,'OTHER-BASE',0.,l) for l in LABELS)
           and -.01 < gain(r,'OWN-COMMON')['low'] <= gain(r,'OWN-COMMON')['high'] < .01 for r in views.values()):
        return 'TRANSFERABLE_CLOCK'
    return 'UNRESOLVED'


def evaluate(raw, frame, split, folds, audit, budget, checkpoint, owned):
    entries, policy = edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        labels, digest = annotate(v, recs, frame)
        rows = [r | {'label': labels[r['group']]} for r in whole.project(recs, audit, budget)]
        readiness = support(rows)
        out = dict(support=readiness, annotation=labels, line_join_sha=digest)
        if readiness['passes']:
            cap = max(len(r['word']) for r in rows)
            fits, training = {}, {}
            for f in sorted({r['fold'] for r in rows}):
                budget()
                build = [r for r in rows if r['fold'] != f]
                assert not ({r['group'] for r in build} & {r['group'] for r in rows if r['fold'] == f})
                fits[f], training[str(f)] = fit(build, cap, audit, budget)
            forecasts, ledger = score(rows, fits, 1723000+100*i, audit, budget)
            out.update(forecasts=forecasts, ledger=ledger, training=training)
        views[v] = out
        checkpoint(dict(view=v, words=len(rows), support=readiness['passes']))
    status = decision(views)
    return dict(outcome=status, decision=dict(score=status), views=views, source_policy_counts=policy)


def qualify():
    width.qualify()
    rows = [dict(group='A0', label='A', kind=((), 1)), dict(group='B0', label='B', kind=((), 2)),
            dict(group='B1', label='B', kind=((), 2)), dict(group='X0', label='UNCLASSIFIED', kind=((), 3))]
    a,h = clocks(rows, False)
    b,_ = clocks([r | {'label': {'A':'B', 'B':'A'}.get(r['label'], r['label'])} for r in rows], True)
    assert h == {'A': {1:1.}, 'B': {2:1.}} and a['COMMON'] == b['COMMON']
    assert a['A'] == b['B'] and a['B'] == b['A'] and a['A'] != a['B']
    def example(own, other, supported=True):
        def interval(value):
            return dict(conditional=dict(mean=value, low=value-.001, high=value+.001))
        known = {'OWN-COMMON':interval(own), 'OWN-OTHER':interval(own+.05-other),
                 'COMMON-BASE':interval(.05), 'OTHER-BASE':interval(other)}
        return {'test':dict(support=dict(passes=supported), forecasts={'KNOWN':known, 'A':known, 'B':known})}
    assert decision(example(.04,.02)) == 'COHORT_SPECIFIC_CLOCK'
    assert decision(example(0.,.05)) == 'TRANSFERABLE_CLOCK'
    assert decision(example(.02,.08)) == 'UNRESOLVED'
    assert decision(example(0.,.05,False)) == 'UNASSESSABLE'


def run_once(sources, split, folds, out, audit, freeze, owned=False):
    phase = 'auditor' if audit else 'producer'
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f'{out}/{phase}_started.json', dict(freeze=freeze, owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        assert peak < 512*1024**2 and time.monotonic()-start < 120
    try:
        (text_path, digest), (meta_path, meta_digest) = list(sources.items())
        base.write(f'{out}/{phase}_metadata_journal.json', dict(path=meta_path, sha256=meta_digest))
        consumed.append(meta_path)
        frame_bytes = (ROOT/meta_path).read_bytes()
        assert len(frame_bytes) < 8*1024**2 and sha256(frame_bytes).hexdigest() == meta_digest
        frame = json.loads(frame_bytes)
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 4*1024**2
            base.write(f'{out}/{phase}_source_journal.json', dict(path=text_path, sha256=digest))
            consumed.append(text_path)
            raw = edits.read_archive(text_path, digest, True)
            result = evaluate(raw, frame, split, folds, audit, budget, checkpoint, owned)
        budget()
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic()-start, peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json', dict(freeze=freeze, error_type=type(error).__name__,
                   error=str(error), consumed=consumed, remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json', dict(native_payload_reads=0))
    qualify()
    path, meta = out+'/invented.jsonl.gz', out+'/invented_annotation.json'
    joins, teachers, classification = [], defaultdict(dict), {}
    with gzip.open(ROOT/path, 'xb') as f:
        for row,split,folds in whole.fixture():
            f.write(encode(row))
            if not row['view'].endswith('|strict-v1'):
                continue
            source, group, locus = (row[k] for k in ('source','folio_group','locus_id'))
            if group not in teachers[source]:
                i = len(teachers[source])
                label = None if i%23 == 0 else LABELS[i%2]
                teachers[source][group] = label
                classification[source+':'+group] = dict(source=source, group=group, teacher=label, records=1,
                    L_codes=[label] if label else [], L_states={'known':1} if label else {'unknown':1},
                    reason='ALL_KNOWN_SAME' if label else 'UNKNOWN_OR_MIXED')
            joins.append(dict(view=source+'_EVA', source_index=len(joins), locus=locus, page=locus.rsplit('.',1)[0],
                              group=group, fold=row['fold']))
    base.write(meta, dict(passes=True, joins=joins, teachers=dict(teachers), classification=classification))
    sources = {p:base.sha(p) for p in (path,meta)}
    for audit in (False,True):
        receipt = run_once(sources, split, folds, out, audit, '0'*40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support']['passes'] and z['forecasts']['UNCLASSIFIED'] for z in r['views'].values())
    base.write(out+'/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
               checks=['exact width normalization','separate projection joins','unknown and reversed labels',
                       'matched support and all decision outcomes','full invented audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source'] == SOURCE and all(base.sha(p) == h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status'] == 'PASS'
    assert len(freeze) == 40 and subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'], cwd=ROOT)).hexdigest() == base.sha(path)
    split, folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE, split, folds, OUT, audit, freeze)))


if __name__ == '__main__':
    main()
