"""Compare adjacent copy and one-edit dependence at fixed slot marginals."""
from collections import defaultdict
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1748 as bound

matched = bound.matched
base,page,edits,aligned,encode = bound.base,bound.page,bound.edits,bound.aligned,bound.encode
SOURCE = bound.SOURCE
OUT = 'results/E1749'
REG = 'data/metadata/E1749_registration.json'
PROTOCOL = 'experiments/E1749_CENTERED_ADJACENCY_PROTOCOL.md'
CODE = 'tools/E1749.py'
EVENTS = ('EDIT','EXACT')
CAP = .95
RIDGE = .5


def centered(event,row,column,mean,scale):
    return (float(event)-row-column+mean)/scale if scale else 0.


def pair_table(left,right,data,audit,slopes_needed):
    fresh,mapped,bb,neighbors,_ = data
    p,q = fresh[left],fresh[right]
    row,col = (mapped[right],q),(mapped[left],p)
    means = bb[left,right]
    scales = [max(row[k].get(w,0.) for w in p)+max(col[k].get(w,0.) for w in q)-means[k] for k in range(2)]
    assert all(s>=0 for s in scales)
    slopes = []
    if slopes_needed:
        for event in range(2):
            pair = []
            for law in range(2):
                if not scales[law]:
                    pair.append(0.)
                    continue
                if audit:
                    x = ((a,b) for a in p for b in (neighbors[a] if event==0 else (a,)) if b in q)
                    v = fsum(p[a]*q[b]*centered(event==law,row[law].get(a,0.),col[law].get(b,0.),
                                                means[law],scales[law]) for a,b in x)
                else:
                    left_overlap = fsum(p[a]*row[event].get(a,0.)*row[law].get(a,0.) for a in p)
                    right_overlap = fsum(q[b]*col[event].get(b,0.)*col[law].get(b,0.) for b in q)
                    v = ((means[event] if event==law else 0.)-left_overlap-right_overlap+
                         means[event]*means[law])/scales[law]
                pair.append(v)
            slopes.append(pair)
    return row,col,means,scales,slopes


def features(rows,fit,data,audit,budget,slopes_needed):
    tables = {}
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        if i%100==0:
            budget()
        if a['locus']!=b['locus']:
            continue
        assert a['group']==b['group'] and a['fold']==b['fold'] and a['i']+1==b['i']
        x,y = a['word'],b['word']
        if x not in fit['stock'] or y not in fit['stock']:
            continue
        key = (a['role'],int(bool(a['kind']))),(b['role'],int(bool(b['kind'])))
        if key not in tables:
            tables[key] = pair_table(*key,data,audit,slopes_needed)
        row,col,mu,scale,slope = tables[key]
        obs = [x!=y and edits.model.adjacent(x,y),x==y]
        d = [centered(obs[k],row[k].get(x,0.),col[k].get(y,0.),mu[k],scale[k]) for k in range(2)]
        assert min(d)>=-1-1e-12
        yield dict(group=a['group'],locus=a['locus'],index=a['i'],event=obs,features=d,means=mu,slopes=slope)


def calibrate(groups,k,audit):
    lists = [[r['features'][k] for r in rs] for rs in groups.values()]
    n = sum(map(len,lists))
    hits = sum(r['event'][k] for rs in groups.values() for r in rs)
    available = n>=100 and len(lists)>=6 and hits>=10
    lam = 0.
    if available:
        def derivative(x):
            if audit:
                d = fsum(v/(len(xs)*(1+x*v)) for xs in lists for v in xs)
            else:
                d = fsum(fsum(v/(1+x*v) for v in xs)/len(xs) for xs in lists)
            return d-RIDGE*x
        if derivative(0.)>0:
            lo,hi = 0.,CAP
            for _ in range(48):
                mid = (lo+hi)/2
                if derivative(mid)>0:
                    lo = mid
                else:
                    hi = mid
            lam = CAP if derivative(CAP)>=0 else (lo+hi)/2
    return dict(weight=lam,qualified=available,pairs=n,groups=len(lists),hits=hits)


def aggregate(groups,seed,audit):
    if not groups:
        return dict(pairs=0,groups=0)
    boot = base.reference_bootstrap if audit else base.bootstrap
    def comparison(fun):
        data = [dict(group=g,glyphs=len(rs),gain_bits=fsum(fun(r) for r in rs)) for g,rs in sorted(groups.items())]
        z = boot(data,seed)['summary']
        z['negative_groups'] = sum(q['gain_bits'] < -1e-10 for q in data)
        return z
    scores = {}
    for i,name in enumerate(EVENTS):
        scores[name+'-IID'] = comparison(lambda r:r['bits'][i])
        scores[name+'-'+EVENTS[1-i]] = comparison(lambda r:r['bits'][i]-r['bits'][1-i])
    adequacy = {}
    for j,event in enumerate(EVENTS):
        adequacy[event] = dict(events=sum(r['event'][j] for rs in groups.values() for r in rs),
            observed=fsum(sum(r['event'][j] for r in rs)/len(rs) for rs in groups.values())/len(groups),gaps={})
        for i,law in enumerate(('IID',*EVENTS)):
            g = comparison(lambda r:float(r['event'][j])-r['expected'][j][i])
            adequacy[event]['gaps'][law] = g
    return dict(pairs=sum(map(len,groups.values())),groups=len(groups),scores=scores,adequacy=adequacy)


def score(rows,seed,audit,budget,checkpoint):
    folds = sorted({r['fold'] for r in rows})
    assert len(folds)==5
    panels,training,ledger = defaultdict(list),{},[]
    for i,fold in enumerate(folds):
        cal = folds[(i+1)%len(folds)]
        target = [r for r in rows if r['fold']==fold]
        calibrators = [r for r in rows if r['fold']==cal]
        build = [r for r in rows if r['fold'] not in (fold,cal)]
        assert not ({r['group'] for r in build}&{r['group'] for r in target+calibrators})
        f,cal_fit = matched.prior.fit(build,audit,budget)
        data = bound.prepare(f,audit,budget)
        groups = defaultdict(list)
        for r in features(calibrators,f,data,audit,budget,False):
            groups[r['group']].append(r)
        weights = [calibrate(groups,k,audit) for k in range(2)]
        cal_graph = data[-1]
        build = [r for r in rows if r['fold']!=fold]
        assert not ({r['group'] for r in build}&{r['group'] for r in target})
        f,fit = matched.prior.fit(build,audit,budget)
        data = bound.prepare(f,audit,budget)
        training[str(fold)] = dict(calibration_fold=cal,calibration=weights,inner_fit=cal_fit,inner_graph=cal_graph,
                                   outer_fit=fit,outer_graph=data[-1])
        lam = [q['weight'] for q in weights]
        for r in features(target,f,data,audit,budget,True):
            r['bits'] = [log2(1+x*v) for x,v in zip(lam,r['features'],strict=True)]
            r['expected'] = [[p,*[p+x*d for x,d in zip(lam,s,strict=True)]]
                             for p,s in zip(r['means'],r['slopes'],strict=True)]
            assert all(0<=p<=1+1e-12 for z in r['expected'] for p in z)
            panels[r['group']].append(r)
            ledger.append(r)
        checkpoint(dict(fold=fold,calibration_fold=cal,eligible=len(ledger)))
    q = aggregate(panels,seed,audit)
    support = bool(panels) and q['pairs']>=500 and q['groups']>=20 and all(
        q['adequacy'][k]['events']>=20 and sum(t['calibration'][i]['qualified'] for t in training.values())>=4
        for i,k in enumerate(EVENTS))
    return dict(support=support,summary=q,training=training,ledger=ledger)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = matched.whole.project(recs,audit,budget)
        views[v] = score(rows,1749000+100*i,audit,budget,checkpoint)
        checkpoint(dict(view=v,support=views[v]['support']))
    outcome,joint = 'UNASSESSABLE',[]
    if all(v['support'] for v in views.values()):
        outcome = 'UNRESOLVED'
        for i,k in enumerate(EVENTS):
            x = [v['summary']['scores'][k+'-'+m] for v in views.values() for m in ('IID',EVENTS[1-i])]
            if all(t['mean']>.015 and t['low']>1e-10 for t in x):
                outcome = k+'_ADVANTAGE'
        for mode in ('IID',*EVENTS):
            x = [(v['summary']['adequacy'][e]['gaps'][mode],bound.EVENTS[e])
                 for e in EVENTS for v in views.values()]
            if all(-m<=t['low'] and t['high']<=m for t,m in x):
                joint.append(mode)
    return dict(outcome=outcome,decision=dict(dependence=outcome,joint_rate_adequacy=joint),views=views,source_policy_counts=policy)


def qualify():
    p,q = {'ab':.1,'ac':.3,'ad':.6},{'ab':.5,'ac':.2,'ad':.3}
    for label in (True,False):
        event = lambda a,b: (a==b)==label
        row = {a:fsum(z for b,z in q.items() if event(a,b)) for a in p}
        col = {b:fsum(z for a,z in p.items() if event(a,b)) for b in q}
        mu = bound.inner(p,row)
        scale = max(row.values())+max(col.values())-mu
        z = {(a,b):u*v*(1+CAP*centered(event(a,b),row[a],col[b],mu,scale))
             for a,u in p.items() for b,v in q.items()}
        assert all(u>0 for u in z.values())
        assert all(abs(fsum(z[a,b] for b in q)-u)<1e-14 for a,u in p.items())
        assert all(abs(fsum(z[a,b] for a in p)-v)<1e-14 for b,v in q.items())
        assert fsum(u for (a,b),u in z.items() if event(a,b))>mu
    a = defaultdict(list)
    for j in range(12):
        a[j] = [dict(features=[.5,-.3],event=[True,False])]*10
    assert calibrate(a,0,False)['weight']==CAP
    assert calibrate(a,1,True)['weight']==0.


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<240
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact finite marginal preservation and positivity','cap and unavailable calibration','independent event expectations','nested full invented forecast and audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
