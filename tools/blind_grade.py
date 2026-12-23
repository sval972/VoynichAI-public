"""Scoring only. The locator does not import this module or the generator."""
from collections import Counter
import numpy as np

def endpoints(t):
    spans=[]
    for a in t['bodies']:
        x=[p[0] for p in a['occupied']]
        spans.append([min(x),max(x)+1])
    return [[l[1],r[0]] for l,r in zip(spans,spans[1:])]

def score(key,outputs,method):
    sums=Counter()
    ranks=[]
    delta=[]
    for t,p in zip(key,outputs,strict=True):
        row=p['row']
        found=row is not None and max(abs(a-b) for a,b in zip(row,t['baseline'],strict=True))<=4
        sums.update(images=1,rows=int(found),row_calls=int(row is not None))
        truth=endpoints(t)
        for want,ans in zip(truth,p[method],strict=True):
            sums['seams']+=1
            if ans is None:continue
            sums['calls']+=1
            ok=found and max(abs(a-b) for a,b in zip(want,ans,strict=True))<=2
            sums['correct']+=int(ok)
            error=(ans[1]-ans[0])-(want[1]-want[0])
            sums.update(error=error,absolute=abs(error))
        j=t['j']
        z=p[method][j]
        ranks.append(None if z is None else z[1]-z[0])
        delta.append(truth[j][1]-truth[j][0])
    assert len(ranks)==2 and delta[1]-delta[0] in (0,4)
    sums['wrong']=sums['calls']-sums['correct']
    sums['abstain']=sums['seams']-sums['calls']
    sums['units']=1
    if None in ranks:sums['unresolved']=1
    else:
        sums['wins' if ranks[1]>ranks[0] else 'ties' if ranks[1]==ranks[0] else 'losses']=1
    return sums

def ratios(c):
    def div(x,y):
        return np.divide(x,y,out=np.full(np.shape(y),np.nan),where=y>0)
    z=2*c['wins']+c['ties']
    return dict(row=div(c['rows'],c['images']),recovery=div(c['correct'],c['seams']),
        wrong_all=div(c['wrong'],c['seams']),wrong_calls=div(c['wrong'],c['calls']),
        signed_error=div(c['error'],c['calls']),abs_error=div(c['absolute'],c['calls']),
        order=div(c['wins'],c['units']),mid=div(z+c['unresolved'],2*c['units']),
        low=div(z,2*c['units']),high=div(z+2*c['unresolved'],2*c['units']))

def aggregate(cases,seed):
    K='images rows row_calls seams calls correct wrong abstain error absolute wins ties losses unresolved units'.split()
    a=np.array([[v[k] for k in K] for v in cases],dtype=np.int64)
    n=len(a)
    totals=dict(zip(K,a.sum(0).tolist()))
    assert sum(totals[k] for k in ['wins','losses','ties','unresolved'])==n
    picks=np.random.default_rng(seed).integers(0,n,size=(2000,n))
    draws=ratios(dict(zip(K,a[picks].sum(1).T)))
    est=ratios(totals)
    report={}
    for k,v in est.items():
        x=np.sort(draws[k])
        report[k]=[float(v),float(x[50]),float(x[1949])] if np.isfinite(x).all() else [float(v) if np.isfinite(v) else None,None,None]
    return dict(totals=totals,metrics=report)

def gates(results,ambiguity,invariance):
    C={z:results[z]['shape']['totals'] for z in results}
    a,b=C['clean'],C['ordinary']
    lin=results['ordinary']['linear']['totals']
    z=C['distractor']
    return dict(recovery=all(10*t['correct']>=9*t['seams'] for t in (a,b)),
        false=all(t['calls']>0 and 20*t['wrong']<=t['calls'] for t in (a,b)),
        better=b['correct']*lin['seams']>lin['correct']*b['seams'],
        planted=all(5*t['wins']>=4*t['units'] for k,t in C.items() if k!='distractor'),
        null=4*z['units']<=5*(2*z['wins']+z['ties']+z['unresolved'])<=6*z['units'],
        honest=ambiguity,invariant=invariance)
