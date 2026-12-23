"""Independent prediction with explicit training-only columns and primal normal equations."""
from collections import Counter,defaultdict
from math import sqrt,isclose
import numpy as np

def direct(rows,y,i,j,z):
    train=[rows[t] for t in i]
    test=[rows[t] for t in j]
    keys=sorted({x for r in train for side in r['sides'] for x in side})
    fields=('quire','variety','hand','split')
    cats=sorted({(name,r[name]) for name in fields for r in train})
    def edge(x):return (x[:1],x[-1:],min(len(x),8))
    shapes=sorted(set(map(edge,keys)))
    def design(r):
        layout=[r['leaf']]+list(r['layout'])
        head=[int(r[k]==v) for k,v in cats]
        first,last=r['sides']
        shape=[]
        words=[]
        for side in (first,last):
            count=Counter(map(edge,side))
            shape.append([count[k]/len(side) for k in shapes])
            count=Counter(side)
            n=sum(count[k] for k in keys)
            words.append([sqrt(count[k]/(n or 1)) for k in keys])
        return (layout,head,np.subtract(*shape),np.subtract(*words))
    a,b,c,d=[np.array(v,float) for v in zip(*(design(r) for r in train+test))]
    m=len(train)
    size=Counter(r['sheet'] for r in train)
    w=np.array([1/size[r['sheet']] for r in train])
    def shift(x):return x-np.average(x[:m],axis=0,weights=w)
    a=shift(a[:,np.ptp(a[:m],axis=0)!=0])
    a/=np.sqrt(np.average(a[:m]**2,axis=0,weights=w))
    def block(x):
        if not np.any(np.ptp(x[:m],axis=0)):return np.zeros_like(x)
        x=shift(x)
        return x/sqrt(np.average(np.sum(x[:m]**2,axis=1),weights=w))
    base=np.column_stack([np.ones(len(a)),block(np.column_stack([b,a])),block(c)])
    for k,x in enumerate((base,np.column_stack([base,block(d)]))):
        pen=np.eye(x.shape[1])
        pen[0,0]=0
        beta=np.linalg.solve(x[:m].T@(w[:,None]*x[:m])+pen,x[:m].T@(w*y[i]))
        np.testing.assert_allclose(x[m:]@beta,z[:,k],atol=1e-10,rtol=1e-10)

def decisions(rows,y,result):
    def audit(r,skip):
        totals=defaultdict(list)
        pred=iter(r['pred'])
        for item,t in zip(rows,y,strict=True):
            if item['sheet']!=skip:
                v=next(pred)
                totals[item['sheet']].append([(a-t)**2 for a in v])
        assert next(pred,None) is None
        a,b=[sum(sum(x[k] for x in group)/len(group) for group in totals.values())/len(totals) for k in [0,1]]
        assert isclose(a,r['base'],abs_tol=1e-12) and isclose(b,r['full'],abs_tol=1e-12)
        if a:assert isclose((a-b)/a,r['reduction'],abs_tol=1e-12)
        else:assert r['reduction'] is None
        return a,b
    a,b=audit(result['main'],None)
    assert set(result['omit'])=={r['sheet'] for r in rows}
    pairs=[audit(result['quire'],None)]+[audit(v,k) for k,v in result['omit'].items()]
    assert result['hit']==bool(a>0 and b<=.9*a and all(x>z for x,z in pairs))
