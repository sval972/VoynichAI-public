"""Exploratory sheet estimates. Accept in-memory records only."""
from collections import Counter,defaultdict
from math import exp2,fsum,isfinite
from random import Random
from statistics import fmean
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_model as m


def summarize(bins,resamples):
    rows=sorted(bins.items())
    d=[v['gain']/v['n'] for h,v in rows]
    answer=dict(n=sum(v['n'] for h,v in rows),sheets=len(rows))
    if not d:
        return answer
    for k in ('base','added','disrupted','gain','net'):
        answer[k]=fmean(v[k]/v['n'] for h,v in rows)
    answer['counts']={
        k:fsum(v[k] for h,v in rows) for k in (
            'immediate','eligible_interrupted','interrupted','new_spelling',
            'base_immediate','added_immediate','base_interrupted','added_interrupted')}
    if len(d)>1:
        om=[fmean(d[:i]+d[i+1:]) for i in range(len(d))]
        answer['drop_one']=(min(om),max(om))
        if resamples:
            rng=Random('sheet-resampling-v1')
            boot=sorted(fmean(rng.choices(d,k=len(d))) for _ in range(resamples))
            answer['fixed_fit_range']=[boot[resamples//40],boot[-1-resamples//40]]
    return answer


def report(rows,arm,common=None,alphabet=m.ABC,resamples=4000):
    m.require(arm in ('strict','local'))
    bank=defaultdict(lambda:defaultdict(Counter))
    fit={}
    for model,c,y,r,logp in m.forecast(rows,arm,alphabet):
        law,weights=model
        if r.fold not in fit:
            fit[r.fold]=dict(weights=weights,training_shifts=law.shifts)
        m.require(all(isfinite(t) and t<=1.e-12 for t in logp.values()))
        score=Counter(logp)
        score.update(n=1,gain=logp['added']-logp['base'],net=logp['added']-logp['disrupted'],
                     new_spelling=int(y not in law.tables[0][None]),immediate=int(y==c.last))
        candidates={'immediate':c.last}
        if c.before not in (None,c.last):
            candidates['interrupted']=c.before
            score.update(eligible_interrupted=1,interrupted=int(y==c.before))
        for name,z in candidates.items():
            ps=m.predict(model,c,z)
            for k in ('base','added'):
                score[k+'_'+name]=exp2(ps[k])
        state=('adjacent' if y==c.last else 'other_recent' if y in c.recent
               else 'older' if c.seen[y] else 'first')
        labels=['all',state,r.split,'hand_'+str(r.hand),'variety_'+str(r.variety)]
        if state not in ('adjacent','other_recent'):
            labels.append('outside_recent')
        if common is not None and c.slot in common.get(r.key(),()):
            labels.append('common')
        for key in labels:
            bank[key][r.sheet].update(score)
    m.require(bank['all'] and sum(v['n'] for v in bank['all'].values())==sum(len(x.pairs(arm)) for x in rows))
    summary={k:summarize(v,resamples if k in ('all','first','outside_recent','common','train','validation') else 0)
             for k,v in bank.items()}
    for cats in [('adjacent','other_recent','older','first'),('train','validation')]:
        m.require(sum(summary.get(k,{}).get('n',0) for k in cats)==summary['all']['n'])
    return dict(fit=fit,support=summary,per_sheet=bank['all'])
