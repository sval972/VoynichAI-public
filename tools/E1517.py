"""New joint inventory/position conditional reference; owned TRAIN only."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json,random,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1504 as old
from tools import E1491 as prior
from tools import E1516_math as core
base,archive,encode=old.base,old.archive,old.encode
OUT='results/E1517';REG='data/metadata/E1517_registration.json';PROTOCOL='experiments/E1517_JOINT_POSITION_INVENTORY_PROTOCOL.md'
SOURCE={'producer':'a53e78e0ac2555ac21fd8c67f484cafe2f6b63617d7c756acfc2976e6a7d0de4','auditor':'35669f09db17fb6e8ba3af6de14d651e60c826009bd94c71920c08741942a53e'}


def digest(x):return sha256(encode(x)).hexdigest()


def prepare(view,split,folds,audit,budget):
    rows=view['rows'];features=view['features'];flags=[x['flags'] for x in features];seen=set();loci=set()
    assert all(type(x['length']) is int and x['length']>0 and type(x['flags']) is int and 0<=x['flags']<4 and len(x['word_digest'])==64 for x in features)
    for r in rows:
        budget();assert r['source_index'] not in seen and r['locus'] not in loci;seen.add(r['source_index']);loci.add(r['locus'])
        assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages'] and r['fold']==folds[r['group']]
        assert 2<=len(r['states'])<=63 and all(type(w) is int and 0<=w<len(features) for w in r['states']) and r['lengths']==[features[w]['length'] for w in r['states']]
    try:rect=core.geometry(rows,audit)
    except AssertionError as e:
        if str(e)!='GEOMETRY_CAP':raise
        return dict(rows=rows,features=features,support=dict(passes=False,geometry_cap_exceeded=True)),None
    state=[r['states'][:] for r in rows];active=changing=0;groups=set()
    for r in rect:
        budget()
        if core.active(state,r,flags):
            active+=1
            if core.delta(state,r,flags,audit):changing+=1;groups.add(rows[r[0]]['group'])
    support=dict(rectangles=len(rect),active_rectangles=active,current_changing_rectangles=changing,current_changing_groups=sorted(groups),passes=changing>=30 and len(groups)>=10,geometry_cap_exceeded=False)
    return dict(rows=rows,features=features,support=support,geometry_sha256=digest(rect)),rect


def counts(state,rows,flags):
    Cs=Counter();Js=Counter()
    for ws,r in zip(state,rows,strict=True):Cs[r['group']]+=core.current(ws,flags);Js[r['group']]+=len(ws)-1
    assert Cs.keys()==Js.keys() and all(j>0 for j in Js.values());return dict(sorted(Cs.items())),dict(sorted(Js.items()))


def score(Cs,Js):return sum((F(1000*Cs[g],Js[g]) for g in sorted(Js)),F())/len(Js)


def chain(start,original,rows,flags,rect,seed,steps,audit,budget):
    state=[ws[:] for ws in start];rng=random.Random(seed);Cs,Js=counts(state,rows,flags);active=changing=0
    for t in range(steps):
        if t%100==0:budget()
        ticket=rng.randrange(2*len(rect))
        if ticket>=len(rect):continue
        r=rect[ticket];i,j,p,q=r
        if audit:
            a,b=flags[state[i][p]],flags[state[i][q]]
            if a==b or flags[state[j][p]]!=b or flags[state[j][q]]!=a:continue
            before=core.current(state[i],flags)+core.current(state[j],flags)
            for k in (i,j):state[k][q],state[k][p]=state[k][p],state[k][q]
            d=core.current(state[i],flags)+core.current(state[j],flags)-before
        else:
            if not core.active(state,r,flags):continue
            d=core.delta(state,r,flags);assert core.apply(state,r,flags)
        Cs[rows[i]['group']]+=d;active+=1;changing+=int(d!=0)
    assert core.invariants(state,rows,flags)==original
    assert counts(state,rows,flags)==(Cs,Js)
    for ws,r in zip(state,rows,strict=True):assert all(r['lengths'][p]==r['lengths'][q] for p,w in enumerate(ws) for q in [r['states'].index(w)])
    return state,dict(seed=seed,proposals=steps,active_moves=active,current_changing_moves=changing,state_sha256=digest(state),group_currents=Cs,statistic_exact=str(score(Cs,Js)))


def reference(data,rect,vi,audit,budget,checkpoint,steps=5000,replicas=199):
    rows=data['rows'];flags=[f['flags'] for f in data['features']];state=[r['states'][:] for r in rows];original=core.invariants(state,rows,flags);Cs,Js=counts(state,rows,flags);observed=score(Cs,Js);seed=1517000+10000*vi
    pivot,pivot_record=chain(state,original,rows,flags,rect,seed,steps,audit,budget);checkpoint(dict(view=vi,stage='PIVOT',record=pivot_record));refs=[]
    for i in range(replicas):
        endpoint,record=chain(pivot,original,rows,flags,rect,seed+1+i,steps,audit,budget);refs.append(record);checkpoint(dict(view=vi,stage='REFERENCE',index=i,record=record))
    varying=[g for g in Js if len({Cs[g],*(r['group_currents'][g] for r in refs)})>1];distinct=len({r['state_sha256'] for r in refs});mobile=distinct>=20 and len(varying)>=8
    xs=[F(r['statistic_exact']) for r in refs];upper=F(1+sum(x>=observed for x in xs),replicas+1);lower=F(1+sum(x<=observed for x in xs),replicas+1);mean=sum(xs,F())/len(xs);difference=observed-mean
    return data|dict(observed_group_currents=Cs,group_junctions=Js,observed_statistic_exact=str(observed),observed_statistic=float(observed),original_state_sha256=digest(state),pivot=pivot_record,references=refs,mobility=dict(distinct_endpoint_hashes=distinct,varying_current_groups=varying,passes=mobile),reference_mean_exact=str(mean),reference_mean=float(mean),difference_exact=str(difference),difference=float(difference),inclusive_upper_exact=str(upper),inclusive_lower_exact=str(lower),positive=upper<=F(1,100) and difference>5,negative=lower<=F(1,100) and difference<-5)


def evaluate(saved,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={};rectangles={}
    for v in base.VIEWS:ready[v],rectangles[v]=prepare(saved['views'][v],split,folds,audit,budget);checkpoint(dict(view=v,stage='SUPPORT',support=ready[v]['support']))
    assert [(len(d['rows']),sum(len(r['states']) for r in d['rows']),len({r['group'] for r in d['rows']})) for d in ready.values()]==[(682,5000,43),(1575,12676,45)]
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_GEOMETRY_CAP' if any(d['support']['geometry_cap_exceeded'] for d in ready.values()) else 'UNASSESSABLE_JOINT_SUPPORT',views=ready)
    views={v:reference(ready[v],rectangles[v],vi,audit,budget,checkpoint) for vi,v in enumerate(base.VIEWS)}
    outcome='UNASSESSABLE_REFERENCE_MOBILITY' if not all(d['mobility']['passes'] for d in views.values()) else 'JOINT_CONTROL_ORIENTATION_EXCESS' if all(d['positive'] for d in views.values()) else 'JOINT_CONTROL_ORIENTATION_DEFICIT' if all(d['negative'] for d in views.values()) else 'UNRESOLVED'
    return dict(outcome=outcome,views=views)


def selfcheck():
    checks=core.selfcheck();features=[dict(word_digest=sha256(str(w).encode()).hexdigest(),length=2,flags=(3*w+w*w//3)%4) for w in range(24)];rows=[dict(group=str(i//3),source_index=i,locus=f'owned.{i}',page='owned',fold=0,states=list(range(8*i,8*i+8)),lengths=[2]*8,tail_digest='0'*64) for i in range(3)];split={'0':dict(split='train',pages=['owned'])};folds={'0':0};view=dict(rows=rows,features=features)
    a,r=prepare(view,split,folds,False,lambda:None);b,s=prepare(view,split,folds,True,lambda:None);assert a==b and r==s and any(core.active([x['states'] for x in rows],t,[f['flags'] for f in features]) for t in r)
    left=reference(a,r,0,False,lambda:None,lambda x:None,steps=37,replicas=23);right=reference(b,s,0,True,lambda:None,lambda x:None,steps=37,replicas=23);assert left==right
    assert score({'a':1,'b':-1},{'a':2,'b':4})==125
    try:prepare(view,{'0':dict(split='validation',pages=['owned'])},folds,False,lambda:None)
    except AssertionError:pass
    else:raise AssertionError('protected role accepted')
    return checks|dict(owned_end_to_end_exact_replay=True,actual_junction_equalgroup_score=True,protected_role_refused=True,fixed_seed_independent_spokes=True)


def main(audit,preflight):
    checks=selfcheck()
    if preflight:print(json.dumps(checks,sort_keys=True));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);path=f'results/E1504/{ph}.json.gz';assert reg['sources'][ph]=={path:SOURCE[ph]} and checks==reg['scientific_checks'] and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1517.py','tools/E1516_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    assert base.load('results/E1504/auditor_complete.json')['status']=='AUDIT_PASS';base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,source=path,sha256=SOURCE[ph]));start=time.monotonic()
    def budget():assert time.monotonic()-start<180,'TIME_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            journal.write(json.dumps(dict(path=path,sha256=SOURCE[ph]))+'\n');journal.flush();saved=json.loads(archive.read_once(path,SOURCE[ph],cap=8*1024**2))
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(saved,audit,budget,checkpoint)
        budget();maximum=None
        if audit:
            receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={OUT+'/producer.json.gz':base.sha(OUT+'/producer.json.gz')};assert result==base.readgz(OUT+'/producer.json.gz');maximum=0
        assert len(encode(result))<32*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,outputs={output:base.sha(output)},seconds=time.monotonic()-start,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
