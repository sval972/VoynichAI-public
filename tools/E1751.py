"""Learn combined and pure adjacent preferences without target groups."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1749 as centered

bound,matched = centered.bound,centered.matched
base,page,edits,aligned,encode = centered.base,centered.page,centered.edits,centered.aligned,centered.encode
SOURCE = centered.SOURCE
OUT = 'results/E1751'
REG = 'data/metadata/E1751_registration.json'
PROTOCOL = 'experiments/E1751_NESTED_JOINT_ADJACENCY_PROTOCOL.md'
CODE = 'tools/E1751.py'
MODES = ('IID','EDIT','EXACT','MIX')
EVENTS = centered.EVENTS
CAP = centered.CAP


def optimize(features,masses,penalty,audit):
    v = np.array(features,dtype=float)
    w = np.array(masses,dtype=float)
    assert v.shape==(len(w),2) and len(w) and abs(fsum(w)-1)<1e-12
    def gradient(a,b):
        den = 1+v[:,0]*a+v[:,1]*b
        assert den.min()>=.05-1e-12
        return (w/den)@v-penalty*np.array([a,b])
    def root(fn,hi):
        if fn(0.)<=0.:
            return 0.
        if fn(hi)>=0.:
            return hi
        lo = 0.
        for _ in range(40):
            mid = (lo+hi)/2
            if fn(mid)>0.:
                lo = mid
            else:
                hi = mid
        return (lo+hi)/2
    def profile(a):
        limit = CAP-a
        b = root(lambda x:gradient(a,x)[1],limit)
        gx,gy = gradient(a,b)
        return b,gx-max(0.,gy) if b==limit else gx
    a = root(lambda x:profile(x)[1],CAP)
    b = profile(a)[0]
    modes = dict(IID=[0.,0.],EDIT=[root(lambda x:gradient(x,0.)[0],CAP),0.],
        EXACT=[0.,root(lambda x:gradient(0.,x)[1],CAP)],MIX=[a,b])
    for name,point in modes.items():
        assert min(point)>=0. and sum(point)<=CAP+1e-12
        if name=='IID':
            continue
        vertices = {'EDIT':[(0.,0.),(CAP,0.)],'EXACT':[(0.,0.),(0.,CAP)],'MIX':[(0.,0.),(CAP,0.),(0.,CAP)]}[name]
        if audit:
            x,y = point
            d = [fsum(p*r[k]/(1+x*r[0]+y*r[1]) for p,r in zip(masses,features,strict=True))
                 -penalty*point[k] for k in range(2)]
        else:
            d = gradient(*point)
        assert max(fsum(g*(v-u) for g,v,u in zip(d,q,point,strict=True)) for q in vertices)<1e-8
    return modes


def weights(pseudo,audit):
    receipts,values,masses = {},[],[]
    for view,groups in pseudo.items():
        n = len(groups)
        receipts[view] = dict(groups=n,pairs=sum(map(len,groups.values())),
            events=[sum(r['event'][i] for rs in groups.values() for r in rs) for i in range(2)])
        for rs in groups.values():
            values.extend(r['features'] for r in rs)
            masses.extend([1/(2*n*len(rs))]*len(rs))
    assert len(pseudo)==2
    supported = all(z['groups']>=20 and z['pairs']>=250 and min(z['events'])>=20 for z in receipts.values())
    penalty = centered.RIDGE/(sum(z['groups'] for z in receipts.values())/2) if supported else None
    params = optimize(values,masses,penalty,audit) if supported else {k:[0.,0.] for k in MODES}
    return dict(qualified=supported,views=receipts,penalty=penalty,models=params)


def summaries(groups,seed,audit):
    q = dict(pairs=sum(map(len,groups.values())),groups=len(groups),contrasts={},rates={})
    if not groups:
        return q
    boot = base.reference_bootstrap if audit else base.bootstrap
    for i,j in ((3,0),(3,1),(3,2),(1,0),(2,0),(1,2)):
        rows = [dict(group=g,glyphs=len(rs),gain_bits=fsum(r['bits'][i]-r['bits'][j] for r in rs))
                for g,rs in sorted(groups.items())]
        t = boot(rows,seed)['summary']
        t['negative_groups'] = sum(r['gain_bits'] < -1e-10 for r in rows)
        q['contrasts'][MODES[i]+'-'+MODES[j]] = t
    for k,event in enumerate(EVENTS):
        row = dict(events=sum(r['event'][k] for rs in groups.values() for r in rs),gaps={})
        for i,name in enumerate(MODES):
            sums = {g:fsum(float(r['event'][k])-r['expected'][k][i] for r in rs) for g,rs in groups.items()}
            rs = [dict(group=g,glyphs=len(v),gain_bits=sums[g]) for g,v in sorted(groups.items())]
            t = boot(rs,seed+1+k)['summary']
            v = [sums[g]/len(r) for g,r in groups.items()]
            total = fsum(v)
            leave = [(total-x)/(len(v)-1) for x in v] if len(v)>1 else []
            t['drop_min']=min(leave) if leave else None
            t['drop_max']=max(leave) if leave else None
            row['gaps'][name] = t
        q['rates'][event] = row
    return q


def evaluate(raw,split,fold_map,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,fold_map,audit,budget,owned)
    rows = {v:matched.whole.project(records,audit,budget) for v,records in entries.items()}
    physical = {}
    for rs in rows.values():
        for r in rs:
            assert physical.setdefault(r['group'],r['fold'])==r['fold']
    folds = sorted(set(physical.values()))
    assert len(folds)==5 and len(rows)==2
    pseudo = {f:{v:defaultdict(list) for v in rows} for f in folds}
    training = {v:dict(inner={},outer={}) for v in rows}
    for v,rs in rows.items():
        by_fold = {k:[r for r in rs if r['fold']==k] for k in folds}
        for a,b in combinations(folds,2):
            build = [r for r in rs if r['fold'] not in (a,b)]
            assert not ({r['group'] for r in build}&{r['group'] for r in by_fold[a]+by_fold[b]})
            fit,receipt = matched.prior.fit(build,audit,budget)
            data = bound.prepare(fit,audit,budget)
            training[v]['inner'][f'{a}/{b}'] = dict(fit=receipt,graph=data[-1])
            for outer,cal in ((a,b),(b,a)):
                for r in centered.features(by_fold[cal],fit,data,audit,budget,False):
                    assert physical[r['group']]!=outer
                    pseudo[outer][v][r['group']].append(r)
            checkpoint(dict(view=v,calibration_pair=[a,b]))
    params = {k:weights(z,audit) for k,z in pseudo.items()}
    views = {}
    for i,(v,rs) in enumerate(rows.items()):
        groups,ledger = defaultdict(list),[]
        for k in folds:
            target = [r for r in rs if r['fold']==k]
            build = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in target}&{r['group'] for r in build})
            fit,receipt = matched.prior.fit(build,audit,budget)
            data = bound.prepare(fit,audit,budget)
            training[v]['outer'][str(k)] = dict(fit=receipt,graph=data[-1])
            lam = params[k]['models']
            for r in centered.features(target,fit,data,audit,budget,True):
                r['bits'] = [log2(1+fsum(a*b for a,b in zip(lam[m],r['features'],strict=True))) for m in MODES]
                r['expected'] = [[mu+fsum(a*b for a,b in zip(lam[m],s,strict=True)) for m in MODES]
                                 for mu,s in zip(r['means'],r['slopes'],strict=True)]
                assert all(0<=p<=1+1e-12 for q in r['expected'] for p in q)
                ledger.append(r)
                groups[r['group']].append(r)
            checkpoint(dict(view=v,outer=k,pairs=len(ledger)))
        q = summaries(groups,1751000+100*i,audit)
        support = q['pairs']>=500 and q['groups']>=20 and all(q['rates'][e]['events']>=20 for e in EVENTS)
        views[v] = dict(support=support,summary=q,training=training[v],ledger=ledger)
    result,adequate = 'UNASSESSABLE',[]
    if sum(r['qualified'] for r in params.values())>=4 and all(r['support'] for r in views.values()):
        tests = [r['summary']['contrasts']['MIX-'+m] for m in MODES[:-1] for r in views.values()]
        result = 'MIX_FORECAST_ADVANTAGE' if all(t['mean']>.015 and t['low']>1e-10 for t in tests) else 'UNRESOLVED'
        for m in MODES:
            checks = [(r['summary']['rates'][e]['gaps'][m],bound.EVENTS[e]) for e in EVENTS for r in views.values()]
            if all(max(abs(t[k]) for k in ('mean','drop_min','drop_max'))<=margin for t,margin in checks):
                adequate.append(m)
    return dict(outcome=result,decision=dict(forecast=result,rate_adequacy=adequate),views=views,
                parameters={str(k):v for k,v in params.items()},source_policy_counts=policy)


def qualify():
    centered.qualify()
    features = [[1.,-.1],[-.1,1.],[-.2,-.2]]*4
    masses = [1/len(features)]*len(features)
    a = optimize(features,masses,.01,False)
    assert a==optimize(features,masses,.01,True)
    assert all(abs(x-CAP/2)<1e-9 for x in a['MIX'])
    def val(p):
        return fsum(log2(1+p[0]*a+p[1]*b) for a,b in features)
    assert val(a['MIX'])>max(val(a[k]) for k in MODES[:-1])
    b = optimize([[-.1,-.2]],[1.],.01,True)
    assert all(t==[0.,0.] for t in b.values())


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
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
    assert all(z['support'] for z in r['views'].values()) and all(v['qualified'] for v in r['parameters'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['joint optimizer known answer and boundary refusal','independent simplex stationarity certificate','physical-group routing across both views','full invented nested forecast and expected rates']))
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
