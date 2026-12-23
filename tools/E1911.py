"""Compare shared and independent segmentation modes at off-fold learned weights."""
from collections import defaultdict
from hashlib import sha256
from itertools import accumulate
from math import expm1, fsum, log, log2
from pathlib import Path
import gc
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1910 as switching

free,partition,markers = switching.free,switching.partition,switching.markers
base,page,encode = switching.base,switching.page,switching.encode
SOURCE = switching.SOURCE
OUT = 'results/E1911'
REG = 'data/metadata/E1911_registration.json'
PROTOCOL = 'experiments/E1911_HELD_SEGMENTATION_SHARING_PROTOCOL.md'
CODE = 'tools/E1911.py'
MODES,COMPONENTS = switching.MODES,switching.MODELS
LN2 = log(2.)
MARGIN = .025


def derivative(terms,weight):
    changes = []
    for sign,t,mass in terms:
        denom = 1.-(1.-weight)*t if sign>0 else 1.-weight*t
        changes.append(sign*mass*t/denom if denom else sign*float('inf'))
    return fsum(changes)


def fit_weight(samples):
    terms = []
    for groups in samples.values():
        for rows in groups.values():
            mass = 1./(len(samples)*len(groups)*sum(z[0] for z in rows))
            for n,sp,bef in rows:
                d = n*(bef-sp)
                terms.append((1 if d>=0 else -1,-expm1(-abs(d)*LN2),mass))
    low,high = derivative(terms,0.),derivative(terms,1.)
    if low==high==0.:
        return .5
    if low<=0.:
        return 0.
    if high>=0.:
        return 1.
    a,b = 0.,1.
    for _ in range(52):
        middle = (a+b)*.5
        g = derivative(terms,middle)
        if g==0.:
            return middle
        if g>0.:
            a = middle
        else:
            b = middle
    return (a+b)*.5


def mixed_log(sp,bef,weight):
    if weight==0.:
        return sp
    if weight==1.:
        return bef
    return partition.logsum([log2(1.-weight)+sp,log2(weight)+bef])


def group_log(scores,weight):
    total = sum(n for n,_,_ in scores)
    sp = fsum(n*a for n,a,_ in scores)
    bef = fsum(n*b for n,_,b in scores)
    line = fsum(mixed_log(n*a,n*b,weight) for n,a,b in scores)
    group = mixed_log(sp,bef,weight)
    return dict(LINE=line/total,GROUP=group/total,SPELL=sp/total,BEFORE=bef/total)


def truth_log(nodes,edges,source,sink,cuts,audit):
    if audit:
        incoming = defaultdict(list)
        for a,targets in edges.items():
            for b,w in targets:
                incoming[b].append((a,w))
        prefix = {source:0.}
        for b in nodes[1:]:
            prefix[b] = partition.logsum([prefix[a]+w for a,w in incoming[b]])
        normalizer = prefix[sink]
    else:
        suffix = {sink:0.}
        for a in reversed(nodes[:-1]):
            suffix[a] = partition.logsum([w+suffix[b] for b,w in edges[a]])
        normalizer = suffix[source]
    steps = [(i,1 if j==0 else 2) for j,i in enumerate(cuts)]+[sink]
    score = fsum(next(w for b,w in edges[a] if b==target)
                 for a,target in zip([source,*steps[:-1]],steps,strict=True))
    return (score-normalizer)/(len(cuts)+1)


def training_scores(training,law,audit,budget):
    grouped = defaultdict(list)
    for locus,row in training.items():
        grouped[row['group']].append((locus,row['tokens']))
    training_data = {}
    identities = []
    for g in sorted(grouped):
        sample = sorted(grouped[g],key=lambda r:(sha256(encode(['E1911',r[0]])).digest(),r[0]))[:3]
        scores = []
        for locus,words in sample:
            budget()
            cuts = tuple(accumulate(map(len,words[:-1])))
            nodes,graphs,source,sink = law.weight_graphs(''.join(words),budget)
            components = {name:truth_log(nodes,edges,source,sink,cuts,audit)
                          for name,edges in zip(free.LAWS,graphs,strict=True) if name in COMPONENTS}
            scores.append((len(words),*(components[k] for k in COMPONENTS)))
            identities.append((g,locus))
        training_data[g] = scores
    return training_data,dict(groups=len(grouped),lines=len(identities),identity_sha=sha256(encode(identities)).hexdigest())


def fold_member(src,rows,held,audit):
    fit = {l:r for l,r in src.items() if r['fold']!=held}
    law = free.PosteriorLaw(list(fit.values()),[r for r in rows if r['fold']!=held],audit)
    return fit,law


def study_scores(views,eligible,audit):
    forecast,calibration = {},{}
    for i,(view,v) in enumerate(views.items()):
        forecast[view],calibration[view] = {},{}
        ledger = v['ledger']
        for j,mode in enumerate(MODES):
            scores = {}
            for k,reference in enumerate((*COMPONENTS,next(x for x in MODES if x!=mode))):
                d = {g:r['score'][mode]-r['score'][reference] for g,r in ledger.items()}
                e = partition.effects.effect(d,1911000+100*i+10*j+k,audit)[0]
                scores[reference] = e | dict(passes=eligible and min(e['mean'],e['deletion'][0])>MARGIN and e['range'][0]>0)
            forecast[view][mode] = scores
            constraints = switching.make_constraints({view:v},mode)
            rates = {}
            for k,(key,margin) in enumerate(free.MARGINS.items()):
                groups = [g for g,r in sorted(ledger.items()) if r['moments']['OBSERVED'][key] is not None]
                vectors = constraints[view+'/'+key][1]
                def estimate(n,d,g):
                    weight = ledger[g]['before_probability']
                    return switching.value(n,weight)/switching.value(d,weight)
                values = {g:(estimate(n,d,g),obs) for g,(n,d,obs) in zip(groups,vectors,strict=True)}
                delta = {g:a-b for g,(a,b) in values.items()}
                e = partition.effects.effect(delta,1911500+100*i+10*j+k,audit)[0]
                metrics = (e['mean'],*e['deletion'],*e['range'])
                rates[key] = e | dict(within=eligible and max(map(abs,metrics))<margin,
                    expected=fsum(a for a,_ in values.values())/len(values),
                    observed=fsum(b for _,b in values.values())/len(values),
                    below=max(metrics)<-margin,above=min(metrics)>margin)
            calibration[view][mode] = rates
    return forecast,calibration


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    flat = {name:markers.spelling.project(src,audit,budget) for name,src in entries.items()}
    views = {name:dict(ledger={},fits={}) for name in entries}
    weights = {}
    for held in sorted({r['fold'] for src in entries.values() for r in src.values()}):
        training_logs,training_info = {},{}
        for name,src in entries.items():
            fit,law = fold_member(src,flat[name],held,audit)
            training_logs[name],training_info[name] = training_scores(fit,law,audit,budget)
            law.log_symbol.cache_clear()
            del law
            gc.collect()
        weight = fit_weight(training_logs)
        weights[str(held)] = dict(before_probability=weight,sources=training_info)
        checkpoint(dict(stage='TRAIN_ONLY_WEIGHT',fold=held,**weights[str(held)]))
        for name,src in entries.items():
            fit,law = fold_member(src,flat[name],held,audit)
            stock = {w for r in fit.values() for w in r['tokens']}
            query = defaultdict(list)
            for r in src.values():
                if r['fold']==held:
                    query[r['group']].append(r['tokens'])
            ledger = views[name]['ledger']
            assert set(query).isdisjoint({r['group'] for r in fit.values()}) and set(query).isdisjoint(ledger)
            for g in sorted(query):
                r = switching.score_group(query[g],law,stock,audit,budget)
                ledger[g] = r | dict(before_probability=weight,score=group_log(r['complete_scores'],weight))
            info = dict(fit_lines=len(fit),query_lines=sum(map(len,query.values())),
                        groups=len(query),edge_opportunities=law.edge_opportunities)
            views[name]['fits'][str(held)] = info
            law.log_symbol.cache_clear()
            del law
            gc.collect()
            checkpoint(dict(view=name,fold=held,**info))
    for name,v in views.items():
        ledger,fits = v['ledger'],v['fits']
        lines = sum(z['moments']['OBSERVED']['lines'] for z in ledger.values())
        pair_groups = sum(z['moments']['OBSERVED']['line_pairs']>0 for z in ledger.values())
        support = lines>=200 and pair_groups>=25 and all(f['edge_opportunities']>=500 for f in fits.values())
        geometry = [(l,r['page'],r['group'],r['fold'],list(map(len,r['tokens']))) for l,r in entries[name].items()]
        v.update(lines=lines,groups=len(ledger),recurrence_groups=pair_groups,support=support,
                 geometry=sha256(encode(geometry)).hexdigest(),
                 scores={m:fsum(r['score'][m] for r in ledger.values())/len(ledger) for m in (*MODES,*COMPONENTS)})
    eligible = all(v['support'] for v in views.values()) and all(
        t['groups']>=25 for w in weights.values() for t in w['sources'].values())
    forecast,calibration = study_scores(views,eligible,audit)
    winners = [mode for mode in MODES if all(all(e['passes'] for e in v[mode].values()) for v in forecast.values())]
    calibrated = [mode for mode in MODES if all(all(e['within'] for e in v[mode].values()) for v in calibration.values())]
    assert len(winners)<=1
    status = 'UNASSESSABLE' if not eligible else 'OPEN'
    if winners:
        status = winners[0]+('_JOINT' if winners[0] in calibrated else '_SCORE_ONLY')
    return dict(outcome='HELD_SEGMENTATION_SHARING_'+status,views=views,forecast=forecast,
                calibration=calibration,weights=weights,winners=winners,calibrated=calibrated,source_policy_counts=policy)


def qualify():
    switching.qualify()
    balanced = [(1,log2(.75),log2(.25)),(1,log2(.25),log2(.75))]
    assert fit_weight({'A':{'group':balanced}})==.5
    assert fit_weight({'A':{'group':balanced[:1]}})==0.
    assert fit_weight({'A':{'group':balanced[1:]}})==1.
    comparison = group_log(balanced,.5)
    assert abs(comparison['LINE']+1.)<1e-15 and abs(comparison['GROUP']-log2(.75*.25)/2)<1e-15
    assert group_log(balanced,0.)['LINE']==group_log(balanced,0.)['SPELL']
    nodes,topology,a,b = partition.graph(6)
    graph = {n:[(d,-float((d[0]-n[0])**2)) for d,_ in v] for n,v in topology.items()}
    for audit in (False,True):
        assert abs(truth_log(nodes,graph,a,b,(2,4),audit)-free.expected_words('abcabc',nodes,graph,a,b,(2,4),audit)[1])<1e-12


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in markers.fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert len(result['weights'])==5 and all(v['support'] for v in result['views'].values())
        assert all(w['sources']['ZL_EVA']['groups']>=25 and w['sources']['IT_EVA']['groups']>=25
                   for w in result['weights'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['weight interior and both endpoints','complete line and group probability',
                'forward versus backward normalization','both full-size invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
