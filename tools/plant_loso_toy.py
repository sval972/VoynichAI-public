"""Invented layouts and exact refits. Does not read any file or make any external call."""
from dataclasses import dataclass,replace
from collections import Counter,defaultdict
from itertools import product
from math import log,log2
import sys
import numpy as np

@dataclass(frozen=True)
class Features:
    sheet:int
    face:int
    order:int
    hand:str
    layout:str
    position:int
    words:tuple

def fake(case,view):
    out=[]
    for s,f,o in product(range(5),range(2),range(2)):
        if s==4 and f:
            continue
        y=o ^ (s%2)
        if case=='metadata':
            y=o
        width=(3+s+f+int(view=='ZL')+10*(case=='metadata' and y))
        marker=('uv' if view=='IT' else '94')[y] if case=='text' else 'q'
        x=Features(s,f,o,str(s%2),str(o if case=='metadata' else f),s*2+o,
                   tuple([marker]+['w']*(width-1)))
        if case=='opaque':
            x=replace(x,words=('k'+str(4*s+2*f+o),)+x.words[1:])
            if s==0:
                y=1
            if s==1 and f and o:
                y='uncertain'
            if s==2 and f and not o:
                y='obscured'
            if s==3 and f:
                if o:
                    continue
            if s==1 and not f and not o:
                y='no plant'
        out.append((x,y))
    return out

def usable(rows):
    block=defaultdict(dict)
    for x,y in rows:
        v=block[x.sheet,x.face]
        assert x.order not in v and x.order in (0,1)
        assert y in (0,1,'no plant','uncertain','obscured')
        v[x.order]=(x,y)
    return [v[o] for v in block.values() if len(v)==2 and all(y in (0,1) for x,y in v.values())
            for o in (0,1)]

def assign(rows,flips):
    return [(x,rows[i^int(flips[x.sheet])][1]) for i,(x,_) in enumerate(rows)]

def raw(x,text):
    cols={('log length',):log(len(x.words)),('hand',x.hand):1,('layout',x.layout):1,
          ('face',x.face):1,('order',x.order):1,('position',):x.position}
    if text:
        cols.update({('presence',k):1 for k in set(x.words)})
    return cols

def matrix(x,cols,text):
    return np.array([[d.get(c,0) for c in cols] for d in (raw(i,text) for i in x)],float)

def transform(v,mean,sd):
    return np.column_stack((np.ones(len(v)),(v-mean)/sd))

def train(rows,text):
    x,y=zip(*rows)
    y=np.array(y,float)
    columns=sorted(set().union(*(raw(a,text) for a in x)))
    v=matrix(x,columns,text)
    mu,sd=v.mean(0),v.std(0)
    sd[sd<1e-12]=1
    m=transform(v,mu,sd)
    size=Counter(a.sheet for a in x)
    w=np.array([1/size[a.sheet] for a in x])
    assert abs(w.sum()-len(size))<1e-12
    beta=np.zeros(m.shape[1])
    def loss(b):
        return w@np.logaddexp(0,(1-2*y)*(m@b))+b@b/2
    for _ in range(40):
        p=np.exp(-np.logaddexp(0,-m@beta))
        gradient=m.T@(w*(p-y))+beta
        if max(abs(gradient))<1e-11:
            break
        h=m.T@((w*p*(1-p))[:,None]*m)+np.eye(len(beta))
        step=np.linalg.solve(h,gradient)
        before=loss(beta)
        for z in range(25):
            candidate=beta-step/(2**z)
            if loss(candidate)<=before+1e-14:
                beta=candidate
                break
        else:
            raise AssertionError('descent')
    else:
        raise AssertionError('no convergence')
    return columns,mu,sd,beta

def predict(model,x,text):
    cols,mu,sd,beta=model
    return transform(matrix(x,cols,text),mu,sd)@beta

def fold(rows,s):
    fit=[row for row in rows if row[0].sheet!=s]
    held=[x for x,_ in rows if x.sheet==s]
    return tuple(predict(train(fit,t),held,t) for t in (False,True))

def score(rows,sheets):
    by=[]
    for s in sheets:
        m,t=fold(rows,s)
        y=np.array([y for x,y in rows if x.sheet==s])
        d=(np.logaddexp(0,(1-2*y)*m)-np.logaddexp(0,(1-2*y)*t))/log(2)
        by.append(d.mean())
        # Replay the held log ratios from actual class probabilities and paired faces.
        def prob(z,a):
            return 1/(1+np.exp((1-2*a)*z))
        bits=[log2(prob(v,a)/prob(u,a)) for v,u,a in zip(t,m,y,strict=True)]
        paired=[(i+j)/2 for i,j in zip(bits[::2],bits[1::2],strict=True)]
        assert abs(sum(paired)/len(paired)-by[-1])<1e-12
    return np.mean(by),tuple(float(v) for v in by)

def enumerate_fits(rows,sheets):
    values=[]
    seen=set()
    for flags in product((0,1),repeat=len(sheets)):
        v=assign(rows,dict(zip(sheets,flags)))
        assert all(a==b and a.sheet==s.sheet and a.face==s.face and a.order!=s.order
                   for i,((a,_),(b,_)) in enumerate(zip(rows,v)) for s in [rows[i^1][0]])
        seen.add(tuple(y for x,y in v))
        z,by=score(v,sheets)
        if not values:
            original=by
        values.append(float(z))
    if all(rows[i][1]!=rows[i^1][1] for i in range(len(rows))):
        assert np.allclose(values,values[::-1],rtol=0,atol=1e-9)
    return values[0],sum(x>=values[0]-1e-9 for x in values),len(values),len(seen),original

def checks():
    data=usable(fake('text','IT'))
    assert len(data)==18
    assert len(usable(fake('opaque','ZL')))==10
    for sheet in range(5):
        swapped=assign(data,{i:i==sheet for i in range(5)})
        assert all((z!=y)==(a.sheet==sheet) for (a,y),(_,z) in zip(data,swapped))
        assert np.array_equal(fold(data,sheet),fold(swapped,sheet))
    special=[(replace(x,words=('novel',)*130,hand='hidden') if x.sheet==4 else x,y) for x,y in data]
    orig=train(data[:-2],True)
    fit=train([(x,y) for x,y in special if x.sheet!=4],True)
    assert orig[0]==fit[0] and all(np.array_equal(a,b) for a,b in zip(orig[1:],fit[1:]))
    assert ('presence','novel') not in fit[0] and ('hand','hidden') not in fit[0]
    cols,mu,sd,beta=fit
    # Direct central differences on an independently summed objective.
    def independent(v):
        total=float(v@v)/2
        for x,y in data[:-2]:
            logit=v[0]+sum(a*(raw(x,True).get(c,0)-b)/d for a,c,b,d in zip(v[1:],cols,mu,sd))
            total+=log(1+np.exp((1-2*y)*logit))/4
        return total
    for d in np.eye(len(beta))*1e-5:
        assert abs(independent(beta+d)-independent(beta-d))<2e-11
    assert usable([(data[0][0],'obscured'),data[1]])==[]
    for w in ('IT','ZL'):
        # The deterministic layout alone predicts the metadata fixture. For the no-signal
        # ensemble each held orientation occurs both ways with the same fit data.
        layout=usable(fake('metadata',w))
        neutral=usable(fake('neutral',w))
        for s in range(5):
            m,t=fold(layout,s)
            assert list(map(int,m>0))==[y for x,y in layout if x.sheet==s]
            assert np.allclose(m,t,rtol=0,atol=1e-10)
            assert np.array_equal(fold(neutral,s),fold(assign(neutral,{i:i==s for i in range(5)}),s))
        # Independent physical lookup, including incomplete sheets.
        for name in ('neutral','opaque'):
            rows=usable(fake(name,w))
            lookup={(x.sheet,x.face,x.order):y for x,y in rows}
            for flags in product((0,1),repeat=5):
                for x,y in assign(rows,dict(enumerate(flags))):
                    assert y==lookup[x.sheet,x.face,x.order^flags[x.sheet]]
    print('label, feature, pair and optimization checks passed')

def main():
    checks()
    for case,view in product(('neutral','metadata','text','opaque'),('IT','ZL')):
        rows=usable(fake(case,view))
        sheets=sorted({x.sheet for x,y in rows})
        results=[]
        for omit in [None]+sheets:
            use=[s for s in sheets if s!=omit]
            result=enumerate_fits([(x,y) for x,y in rows if x.sheet in use],use)
            results.append(result)
        z,k,n,count,by=results[0]
        print(case,view,len(rows)//2,len(sheets),round(z,7),k,n,count,
              'per sheet',[round(t,5) for t in by],
              'drops',[(s,round(a,6),b,c,e) for s,(a,b,c,e,_) in zip(sheets,results[1:])],flush=True)
        if case in ('neutral','metadata'):
            assert all(abs(a)<1e-10 and b==c for a,b,c,_,_ in results)
        if case=='text':
            assert all(a>0 for a,_,_,_,_ in results)
    print('all refits complete')

if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise SystemExit(2)
    main()
