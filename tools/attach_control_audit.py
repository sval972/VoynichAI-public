"""Read only synthetic receipts and masked support. No refitting or access to original lines."""
from collections import Counter,defaultdict
from math import exp,log,log1p,sqrt,fsum,log2
from statistics import fmean as mean
from pathlib import Path
import sys,json,hashlib
import numpy as np

P=Path(__file__).resolve().parents[1]/'reports/line_attachment'
def near(x,y):
    assert abs(x-y)<1e-10
def loss(y,z):
    z=z if y==0 else -z
    return (max(z,0)+log1p(exp(-abs(z))))/log(2)
def err(y,z):return .5 if z==0 else float(y!=(z>0))
def wilson(k):
    z=1.95996398454
    r=z*sqrt(k*(1-k/20)+z*z/4)
    return [(k+z*z/2+t*r)/(20+z*z) for t in (-1,1)]
def audit(w,wi,arm,t,support,out):
    raw=(P/'controls'/(w+'_'+t+'.json')).read_bytes()
    d=json.loads(raw)
    assert d['witness']==wi and d['arm']==arm and max(d['gradient'])<=1e-8
    h=d['sheets']
    n=len(h)
    g=defaultdict(list)
    for i,s in enumerate(h):
        g[s].append(i)
    assert n==support['all']['selected'] and len(g)==support['all']['sheets']
    for s,I in g.items():
        assert len(I)==support['sheet/'+s]['selected']
        assert len(set(d['folds'][i] for i in I))==1
    for j in range(5):
        assert d['folds'].count(j)==support['fold/'+str(j)]['selected']
    if wi not in out:out[wi]={}
    stored=out[wi]
    shared=[h,d['folds'],d['active'],d['expected_vs_layout'],d['common']]
    if not arm:
        stored['shared']=shared
        assert set(d['assignment_prob'])=={.5}
    else:assert shared==stored['shared']
    if arm==1:stored['layout']=d['assignment_prob']
    if arm==2:
        for l,p,a,k in zip(stored['layout'],d['assignment_prob'],d['active'],d['expected_vs_layout'],strict=True):
            near(abs(log(p/(1-p))-log(l/(1-l))),3 if a else 0)
            near(p*log2(p/l)+(1-p)*log2((1-p)/(1-l)),k)
    y=d['labels']
    assert len(y)==n and all(len(t)==20 for t in y)
    for model in d['fits']:
        assert len(model)==5
        for fit in model:
            for j,p in enumerate(fit['penalty']):
                assert min((v[j],-x) for x,v in zip((1,10,100),fit['loss'],strict=True))[1]==-p
    assert len(d['logits'])==2 and all(len(m)==n and all(len(q)==20 for q in m) for m in d['logits'])
    values={s:dict(n=len(I),affected=sum(d['active'][i] for i in I),
                   expected=mean(d['expected_vs_layout'][i] for i in I),
                   base=[],extended=[],base_err=[],extended_err=[],ties=[]) for s,I in g.items()}
    calls=[]
    gates=Counter()
    for j in range(20):
        assert np.array_equal(np.random.Generator(np.random.PCG64([20261221,8191,wi,arm,j])).uniform(size=n)
                              <np.array(d['assignment_prob']),[r[j] for r in y])
        for s,I in g.items():
            for name,z in zip(('base','extended'),d['logits']):
                values[s][name].append(mean(loss(y[i][j],z[i][j]) for i in I))
                values[s][name+'_err'].append(mean(err(y[i][j],z[i][j]) for i in I))
                if name=='extended':values[s]['ties'].append(sum(z[i][j]==0 for i in I))
        b,e=[mean(v[m][j] for v in values.values()) for m in ('base','extended')]
        gains={s:v['base'][j]-v['extended'][j] for s,v in values.items()}
        low=min(mean(x for s,x in gains.items() if s!=omit) for omit in g)
        for name,x in zip(('base','extra','gain','min_drop'),(b,e,b-e,low)):near(x,d['summary'][name][j])
        parts=(b-e>=.01,e<1,low>0)
        gates[''.join(str(int(p)) for p in parts)]+=1
        assert all(parts)==d['summary']['passes'][j]
        if all(parts):calls.append(j)
    for v in values.values():
        for k,a in v.items():
            if isinstance(a,list):v[k]=mean(a)
        v['gain']=v['base']-v['extended']
    averages={k:mean(v[k] for v in values.values()) for k in ('base','extended','gain','base_err','extended_err','expected')}
    return dict(hash=hashlib.sha256(raw).hexdigest(),common=d['common'],active=sum(d['active']),
                distinct_sheets=sum(v['affected']>0 for v in values.values()),active_mass=mean(v['affected']/v['n'] for v in values.values()),
                calls=calls,interval=wilson(len(calls)),gates=gates,overall=averages,by_sheet=values)
if __name__=='__main__':
    assert __debug__ and sys.flags.isolated
    support=json.loads((P/'support.json').read_bytes())
    out={}
    results={}
    for wi,w in enumerate(('IT','ZL')):
        for arm,t in enumerate(('coin','layout','signal')):
            d=audit(w,wi,arm,t,support[w]['support'],out)
            results[w+'_'+t]=d
            print(w,t,{k:v for k,v in d.items() if k!='by_sheet'})
    b=json.dumps(results,indent=1,sort_keys=True,allow_nan=False).encode()+b'\n'
    dest=P/'calibration.json'
    if dest.exists():assert dest.read_bytes()==b
    else:
        with dest.open('xb') as f:f.write(b)
