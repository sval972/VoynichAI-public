"""Complete raw-row CV joint scores, group resampling and fixed generation gates."""
from collections import defaultdict,Counter
from fractions import Fraction as F
from math import fsum,log
import random
import numpy as np
from src.statistics import unconditioned_rows as u
from src.statistics.random_row_density import RisingDensity,combine,integrated
from tools.unconditioned_rows_oracle import OracleBase,GammaDensity,counts,OracleSampler
CORE=('source_index','locus','page','group','fold')

def encode_rows(rows):return [dict(context=list(h),counts=dict(c)) for h,c in sorted(rows.items())]
def bases(models,audit=False):return {int(f):(OracleBase if audit else u.Base).from_snapshot(m['snapshot']) for f,m in models.items()}

def score_view(rows,models,seed,audit=False,reps=2000,budget=lambda:None,checkpoint=lambda kind,packet:None):
    bb=bases(models,audit);folds=[];internal={};expected=set(range(5));assert set(bb)==expected and set(r['fold'] for r in rows)==expected
    for fold in range(5):
        base=bb[fold];engine=(GammaDensity if audit else RisingDensity)(base);rr=[r for r in rows if r['fold']==fold];by=defaultdict(list)
        for r in rr:by[r['group']].append(r)
        assert set(by)==set(models[str(fold)]['query_groups']) and not set(by)&set(models[str(fold)]['fit_groups'])
        groups=[];firstp=dict(zip(base.alphabet,base.first_prob))
        for g,selected in sorted(by.items()):
            selected=sorted(selected,key=lambda r:r['source_index']);records=[counts(r['line'],base.cap) if audit else u.extract(r['line'],base.cap) for r in selected]
            assert all((r['glyphs'],r['K'])==(s['glyphs'],s['K']) for r,s in zip(records,selected))
            if audit:
                combined=defaultdict(Counter)
                for rec in records:
                    for h,c in rec['counts'].items():combined[h].update(c)
                combined=dict(combined)
            else:combined=u.merge_counts(records)
            first=fsum(log(float(firstp[r['first']])) for r in records);line=first+fsum(integrated(engine,r['counts']) for r in records);group=first+integrated(engine,combined);fixed=first+engine.fixed(combined)
            groups.append(dict(group=g,fold=fold,lines=len(selected),glyphs=sum(r['glyphs'] for r in records),first_logp=first,logp=dict(GLOBAL=fixed,LINE=line,GROUP=group),counts=combined,source_indices=[r['source_index'] for r in selected]));budget()
        cohort_counts=combine([(g['counts'],1) for g in groups]);logs={m:fsum(g['logp'][m] for g in groups) for m in ('GLOBAL','LINE','GROUP')};logs['COHORT']=fsum(g['first_logp'] for g in groups)+integrated(engine,cohort_counts)
        folds.append(dict(fold=fold,glyphs=sum(g['glyphs'] for g in groups),logp=logs,groups=[{**{k:v for k,v in g.items() if k!='counts'},'transition_counts':encode_rows(g['counts'])} for g in groups]));internal[fold]=(groups,engine);checkpoint('fold',folds[-1]);budget()
    total_glyphs=sum(f['glyphs'] for f in folds);normal=log(2)*total_glyphs;points={m:fsum(f['logp']['GROUP']-f['logp'][m] for f in folds)/normal for m in ('GLOBAL','LINE','COHORT')}
    rng=np.random.Generator(np.random.PCG64(seed));donors=[];draws={m:[] for m in points}
    for rep in range(reps):
        dd={};totals=Counter();denom=0
        for fold in range(5):
            groups,engine=internal[fold];ix=list(map(int,rng.integers(0,len(groups),size=len(groups))));dd[str(fold)]=ix;weights=Counter(ix);denom+=sum(groups[i]['glyphs'] for i in ix)
            for mode in ('GLOBAL','LINE','GROUP'):totals[mode]+=fsum(groups[i]['logp'][mode] for i in ix)
            if audit:
                cc=defaultdict(Counter)
                for i in ix:
                    for h,c in groups[i]['counts'].items():cc[h].update(c)
                cc=dict(cc)
            else:cc=combine([(groups[i]['counts'],int(w)) for i,w in weights.items()])
            totals['COHORT']+=fsum(groups[i]['first_logp'] for i in ix)+integrated(engine,cc)
        assert denom>0;donors.append(dd)
        for mode in draws:draws[mode].append((totals['GROUP']-totals[mode])/(log(2)*denom))
        if (rep+1)%100==0:checkpoint('bootstrap',dict(first_rep=rep-99,donors=donors[-100:],draws={m:ds[-100:] for m,ds in draws.items()}))
        if rep%25==0:budget()
    comparisons={}
    for mode,ds in draws.items():
        if audit:
            ss=sorted(ds)
            def quant(p):
                x=(len(ss)-1)*p;i=int(x);return ss[i]+(ss[min(i+1,len(ss)-1)]-ss[i])*(x-i)
            low,high=quant(.025),quant(.975)
        else:low,high=map(float,np.quantile(ds,[.025,.975],method='linear'))
        comparisons[mode]=dict(gain=points[mode],lower=low,upper=high,margin=.01,passes=points[mode]>=.01 and low>0)
    return dict(folds=folds,total_glyphs=total_glyphs,comparisons=comparisons,bootstrap=dict(donors=donors,draws=draws),new_source_role='all_nonempty_prose')

def generate(templates,models,view_index,rep,mode,audit=False,budget=lambda:None,seed_offset=0,precomputed_bases=None,checkpoint=lambda packet:None):
    assert mode in ('GLOBAL','GROUP');assert all(set(r)==set(CORE) for r in templates),'No query K/strings/firstword in generation templates'
    bb=bases(models,audit) if precomputed_bases is None else precomputed_bases;out=[];states=[]
    for fold in range(5):
        seed=(1174000 if mode=='GLOBAL' else 1274000)+1000000*view_index+1000*fold+rep+seed_offset;rng=random.Random(seed);by=defaultdict(list)
        for r in templates:
            if r['fold']==fold:by[r['group']].append(r)
        assert set(by)==set(models[str(fold)]['query_groups'])
        for g,rr in sorted(by.items()):
            sampler=OracleSampler(bb[fold],mode) if audit else u.Urn(bb[fold],mode)
            for r in sorted(rr,key=lambda x:x['source_index']):out.append(dict(r,**sampler.sample(rng)))
            budget()
        states.append(dict(fold=fold,seed=seed,final_rng=rng.getstate()));checkpoint(dict(records=[r for r in out if r['fold']==fold],state=states[-1],mode=mode,rep=rep,synthetic_seed_offset=seed_offset))
    return dict(records=sorted(out,key=lambda r:r['source_index']),states=states,mode=mode,rep=rep,synthetic_seed_offset=seed_offset)

def stats(records,audit=False):
    by=defaultdict(list)
    for r in records:by[r['group']].append(r)
    groups=[];cells=[0,0,0,0];all_words=0;all_lines=0;forced=0
    for g,rr in sorted(by.items()):
        counters=[];sizes=[];ds=[]
        for r in rr:
            ws=r['line'].split(' ');assert ws and all(ws) and set(r['line'])<=set(u.ALPHABET)|{' '};N=sum(map(len,ws));assert N==r['glyphs']<=u.CAP and len(ws)==r['K'];is_forced=N==u.CAP
            if 'forced' in r:assert r['forced']==is_forced
            forced+=is_forced;all_words+=len(ws);all_lines+=1;counters.append(Counter(ws));sizes.append(len(ws))
            for a,b in zip(ws,ws[1:]):cells[2*int(a[-1]=='y')+int(b[0]=='q')]+=1
            if len(ws)>=3:ds.append(F((len(ws)-2)*len(ws[0])-sum(map(len,ws[1:-1])),len(ws)-2))
        if audit:
            previous=Counter();used=0;e=0;A=0
            for c,n in zip(counters,sizes):
                e+=sum(nu*previous[w] for w,nu in c.items());A+=used*n;previous.update(c);used+=n
        else:
            total=Counter()
            for c in counters:total.update(c)
            e=(sum(n*n for n in total.values())-sum(sum(n*n for n in c.values()) for c in counters))//2;A=(sum(sizes)**2-sum(n*n for n in sizes))//2
        assert 0<=e<=A;groups.append(dict(group=g,lines=len(rr),words=sum(sizes),equal_pairs=e,all_pairs=A,C=str(F(e,A)) if A else None,D=str(sum(ds,F(0))/len(ds)) if ds else None,D_lines=len(ds)))
    cs=[F(g['C']) for g in groups if g['C'] is not None];ds=[F(g['D']) for g in groups if g['D'] is not None];ny=sum(cells[:2]);y=sum(cells[2:]);coverage=dict(C_groups=len(cs),D_groups=len(ds),non_y_boundaries=ny,y_boundaries=y,ready=len(cs)>=20 and len(ds)>=20 and min(ny,y)>=100)
    return dict(groups=groups,boundary_cells=cells,coverage=coverage,forced_hits=forced,lines=all_lines,values=dict(B=str(F(cells[3],y)-F(cells[1],ny)) if min(ny,y)>0 else None,C=str(sum(cs,F(0))/len(cs)) if cs else None,D=str(sum(ds,F(0))/len(ds)) if ds else None,meanK=str(F(all_words,all_lines))))

def quantile(xs,p):
    ss=sorted(xs);x=(len(ss)-1)*p;i=x.numerator//x.denominator;a=x-i
    return ss[i] if a==0 else ss[i]*(1-a)+ss[i+1]*a
def compare(observed,cohorts):
    assert len(cohorts)==39 and observed['coverage']['ready'] and all(c['coverage']['ready'] for c in cohorts)
    result={}
    for feature,margin in [('B',F(1,20)),('C',F(1,1000)),('D',F(1,10)),('meanK',F(1,2))]:
        value=F(observed['values'][feature]);refs=[F(c['values'][feature]) for c in cohorts];low,mid,high=[quantile(refs,p) for p in (F(1,40),F(1,2),F(39,40))]
        flag='UNDER' if value>high and value-mid>margin else 'OVER' if value<low and mid-value>margin else 'NOT_FLAGGED'
        result[feature]=dict(observed=str(value),lower=str(low),median=str(mid),upper=str(high),gap=str(value-mid),margin=str(margin),flag=flag,observed_float=float(value),median_float=float(mid),gap_float=float(value-mid))
    rate=F(sum(c['forced_hits'] for c in cohorts),sum(c['lines'] for c in cohorts));return dict(features=result,forced_fraction=str(rate),forced_tail_passes=rate<=F(1,1000))
def decision(predictions,comparisons,coverage_ready):
    if not coverage_ready:return 'UNASSESSABLE_JOINT_COVERAGE'
    ok=len(predictions)==2 and all(c['passes'] for p in predictions.values() for c in p['comparisons'].values()) and len(comparisons)==2 and all(c['forced_tail_passes'] and all(f['flag']=='NOT_FLAGGED' for f in c['features'].values()) for c in comparisons.values())
    return 'COMPLETE_RANDOM_ROW_CRITERION_MET' if ok else 'CRITERION_NOT_MET'

def near(a,b,path='root'):
    if isinstance(a,dict):
        assert isinstance(b,dict) and set(a)==set(b),path
        for k,v in a.items():near(v,b[k],path+'.'+k)
    elif isinstance(a,(list,tuple)):
        assert isinstance(b,(list,tuple)) and len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):near(x,y,path+'['+str(i)+']')
    elif isinstance(a,float):
        tol=1e-7 if '.logp' in path or 'first_logp' in path else 1e-10
        assert isinstance(b,(int,float)) and abs(a-b)<=tol,(path,a,b,tol)
    else:assert a==b,(path,a,b)
