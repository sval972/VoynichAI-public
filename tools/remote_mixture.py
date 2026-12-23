"""E2413. In-memory distributions and cross-fits only. Higher log scores are better."""
import sys,math
from pathlib import Path
from hashlib import sha256
from random import Random
from collections import Counter,defaultdict
from itertools import groupby
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_model as m
from remote_opportunity import byline,need
LABELS=('base','added','disrupted')
PARTS=m.NAMES[:-1]+('shape','exact','reassigned')
SEED='E2413-side-shuffle-1/'
NEG=m.NEG

class Base(m.Law):
    """Same 12 backoff components. Never build an identity transition table."""
    def __init__(self,rows,abc):
        self.alphabet=abc
        self.tables=[defaultdict(Counter) for _ in range(8)]
        self.letters=defaultdict(Counter)
        for r,ids in m.catalog(rows,'strict',abc):
            for j in sorted(ids):
                y=r.slots[j]
                self.tables[0][None][y]+=1
                for a,b in zip('^'+y,y+'$'):
                    self.letters[a][b]+=1
                if j-1 in ids:
                    x=r.slots[j-1]
                    for i,key in enumerate(self.keys(m.location(r,j-1),x,x)[:5],1):
                        self.tables[i][key][y]+=1
        self.sizes=[{k:v.total() for k,v in t.items()} for t in self.tables]
        need(self.sizes[0].get(None,0)>0)

def deletions(x):
    return {x[:i]+x[i+1:] for i in range(len(x))}

class Donors:
    def __init__(self,rows,abc):
        self.sheets={x.sheet for x in rows}
        self.view={x.w for x in rows}
        self.pages=sorted({x.page for x in rows})
        self.base=Base(rows,abc)
        self.vocab={a:i for i,a in enumerate(sorted(self.base.tables[0][None]))}
        pidx={p:i for i,p in enumerate(self.pages)}
        self.bags=np.zeros((len(self.vocab),len(self.pages)),dtype=float)
        for r in rows:
            for i in r.ids('strict'):
                self.bags[self.vocab[r.slots[i]],pidx[r.page]]+=1
        self.totals=self.bags.sum(axis=0)
        self.edges=defaultdict(set)
        self.short=defaultdict(set)
        bins=defaultdict(list)
        for a,i in self.vocab.items():
            loc=np.flatnonzero(self.bags[i])
            self.edges[m.edge(a)].update(loc)
            bins[m.edge(a),len(loc).bit_length()-1].append(a)
            for t in deletions(a):
                self.short[t].add(a)
        self.perm={}
        self.movable=set()
        for k,types in bins.items():
            z=types.copy()
            Random(sha256((SEED+repr(k)).encode()).digest()).shuffle(z)
            self.perm.update(zip(types,z))
            if len(types)>1:
                self.movable.update(types)
        self.stats=[len(self.vocab),len(self.movable),sum(a!=z for a,z in self.perm.items())]
        self.cache={}
        self.abc=abc

    def close(self,a):
        pool={a,*self.short.get(a,())}
        for t in deletions(a):
            pool.add(t)
            pool.update(self.short.get(t,()))
        return sorted(self.vocab[t] for t in pool if t in self.vocab and (t==a or m.one(t,a)))

    def selector(self,a):
        if a in self.cache:
            return self.cache[a]
        # Original a determines the exclusion even for a permuted query.
        close=self.close(a)
        left=self.totals-self.bags[close].sum(axis=0)
        weights=np.zeros((3,len(left)))
        def where(key):
            return np.flatnonzero(self.bags[self.vocab[key]]) if key in self.vocab else []
        alt=self.perm.get(a,a)
        fallback=np.zeros(3)
        for i,ix in enumerate((sorted(self.edges.get(m.edge(a),())),where(a),where(alt))):
            take=[j for j in ix if left[j]>0]
            if take:
                weights[i,take]=1/(left[take]*len(take))
            else:
                fallback[i]=1.
        need(np.all(np.abs(np.einsum('ij,j->i',weights,left)+fallback-1)<1e-10))
        stats=(1,int(a in self.vocab),int(a in self.movable),int(alt!=a),
               int(fallback[1]==0),int(not np.array_equal(weights[1],weights[2])))
        self.cache[a]=weights,fallback,close,stats
        return self.cache[a]

class Remote:
    """Growing remote prefix. All selectors are fixed before asking about any outcome."""
    def __init__(self,d):
        self.d=d
        self.present=set()
        self.weights=np.zeros((3,len(d.pages)))
        self.fallback=np.zeros(3)
        self.skip=defaultdict(list)
        self.exposure=np.zeros(6,dtype=np.int64)

    def advance(self,anchors):
        need(self.present.issubset(anchors))
        for a in anchors:
            if a not in self.present:
                weights,back,close,stats=self.d.selector(a)
                self.present.add(a)
                self.weights+=weights
                self.fallback+=back
                self.exposure+=stats
                for j in close:
                    self.skip[j].append(a)

    def logs(self,y,unigram):
        need(len(self.present)>0)
        mass=np.zeros(3)
        v=self.d.vocab.get(y)
        if v is not None:
            banned=self.skip.get(v,())
            if not banned:
                mass=self.weights@self.d.bags[v]
            elif len(banned)<len(self.present):
                # Sum non-negative weights directly to avoid subtraction near zero.
                blocked=set(banned)
                w=sum(self.d.cache[a][0] for a in sorted(self.present) if a not in blocked)
                mass=w@self.d.bags[v]
        return tuple(m.plus(math.log2(p) if p else NEG,math.log2(b)+unigram if b else NEG)
                     -math.log2(len(self.present)) for p,b in zip(mass,self.fallback))

def evaluate(d,test):
    need(d.view=={r.w for r in test} and not d.sheets.intersection(r.sheet for r in test)
         and set(d.pages).isdisjoint(r.page for r in test))
    contexts=iter(m.stream(test,'strict',d.abc))
    for _,group in groupby(byline(test,d.abc),key=lambda x:x[0].page):
        pool=Remote(d)
        for row,ids,anchors in group:
            pool.advance(anchors)
            for i in sorted(ids):
                if i+1 not in ids:
                    continue
                c,y,r=next(contexts)
                need(r is row and c.slot==i)
                if anchors:
                    v=d.base.parts(c,y)[:12]
                    yield c,y,r,v+pool.logs(y,v[1]),tuple(map(int,pool.exposure))
    need(next(contexts,None) is None)

def choose(z,j):
    return z[:13]+(() if j==0 else (z[12+j],))

def weights(records):
    z=np.array(records,dtype=float)
    need(z.ndim==2 and z.shape[1]==15 and len(z)>0)
    fitted=[]
    for j in range(3):
        t=z[:,list(choose(tuple(range(15)),j))]
        v=np.exp2(t-t.max(axis=1)[:,None])
        n,k=v.shape
        w=np.full(k,1/k)
        for _ in range(m.STEPS):
            tmp=v*w
            w=(1+(tmp/tmp.sum(axis=1)[:,None]).sum(axis=0))/(n+k)
        need(abs(sum(w)-1)<1e-10 and min(w)>0)
        fitted.append(tuple(map(float,w)))
    return fitted

def fit(rows,abc):
    folds=sorted({r.fold for r in rows})
    need(len(folds)>=2)
    obs=[]
    for f in folds:
        d=Donors([r for r in rows if r.fold!=f],abc)
        obs.extend(v for _,_,_,v,_ in evaluate(d,[r for r in rows if r.fold==f]))
    return weights(obs),len(obs)

def predict(z,w):
    return [m.mix(choose(z,j),coef) for j,coef in enumerate(w)]

def aggregate(rows,abc):
    bins=defaultdict(lambda:defaultdict(Counter))
    exposure=Counter()
    details={}
    names=('references','known','movable','changed','supported','changed_pool')
    folds=sorted({r.fold for r in rows})
    need(folds==list(range(5)))
    for f in folds:
        train=[r for r in rows if r.fold!=f]
        test=[r for r in rows if r.fold==f]
        w,n=fit(train,abc)
        d=Donors(train,abc)
        details[f]=dict(weights=w,tuning=n,key_counts=d.stats)
        for c,y,r,z,ex in evaluate(d,test):
            scores=predict(z,w)
            need(all(math.isfinite(v) and v<=1.e-10 for v in scores))
            exposure.update(dict(zip(names,ex)))
            exposure['event_changed_pool']+=int(ex[-1]>0)
            exposure['event_supported']+=int(ex[-2]>0)
            exposure['event_score_changed_component']+=int(z[-2]!=z[-1])
            # Reporting strata only. Never passed to the predictors or used for fitting.
            first=y not in c.seen
            distant=first and not any(m.one(t,y) for t in c.seen)
            for tag in ('all',r.split,'first' if first else 'seen','distant' if distant else 'related'):
                bucket=bins[tag][r.sheet]
                bucket.update(dict(zip(LABELS,scores)))
                bucket.update(n=1,gain=scores[1]-scores[0],net=scores[1]-scores[2])
    return dict(fits=details,bins=bins,exposure=exposure,components=PARTS)
