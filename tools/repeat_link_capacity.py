"""Internal E2412 layout-only repeat opportunities and artificial hits."""
import itertools as it
import json
from math import sqrt, comb
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sheet_pair_layouts as source

ROOT = Path(__file__).resolve().parents[1]
RATES = [(177,19502), (73,7640)]
N = 4000

def runs(slots):
    assert slots == sorted(set(slots)) and all(i >= 0 for i in slots)
    for _,group in it.groupby(enumerate(slots), lambda z:z[1]-z[0]):
        a = [i for k,i in group]
        if len(a)>1:
            yield a[:-1]

def starts(xs):
    return np.cumsum([0]+xs[:-1])

def choose(n):
    return n*(n-1)//2

class Layout:
    def __init__(self,rows):
        # Rows ordered by face and line. No bridging within an incomplete row.
        assert len({k for h,f,k,s in rows}) == len(rows)
        self.face = []
        self.line = []
        per_face, per_line, links = [], [], []
        self.keys = []
        for (h,f),g in it.groupby(sorted(rows),key=lambda x:x[:2]):
            a = len(per_line)
            for _,_,k,slots in g:
                b = len(links)
                for r in runs(slots):
                    links.append(len(r))
                    self.keys.extend((f,k,i) for i in r)
                if len(links)>b:
                    self.line.append(k)
                    per_line.append(len(links)-b)
            if len(per_line)>a:
                self.face.append((h,f))
                per_face.append(len(per_line)-a)
        assert len(set(f for h,f in self.face)) == len(self.face)
        self.r, self.l, self.f = map(starts,(links,per_line,per_face))
        self.nr = np.array(links)
        self.nl = np.add.reduceat(self.nr,self.l)
        self.nf = np.add.reduceat(self.nl,self.f)
        self.short = []
        for d in (1,2):
            i = np.arange(len(self.keys))
            self.short.append((i+d < np.repeat(self.r+self.nr,self.nr))[None,:])
        self.within, self.cross = [x[0] for x in self.counts(np.ones((1,len(self.keys)),bool))]
        assert np.array_equal(self.within,np.add.reduceat(np.add.reduceat(choose(np.maximum(0,self.nr-2)),self.l),self.f))
        assert np.array_equal(self.cross,choose(self.nf)-np.add.reduceat(choose(self.nl),self.f))
        ok = (self.within>0)&(self.cross>0)
        self.ok = ok
        H = np.array([h for h,f in self.face])
        self.groups = sorted(set(H))
        self.mass = np.zeros(len(H))
        for h in set(H[ok]):
            a = (H==h)&ok
            self.mass[a] = 1/(sum(a)*len(set(H[ok])))
        if ok.any():assert abs(self.mass.sum()-1)<1e-12
        self.book = {}
        for h in self.groups:
            m = H==h
            u = m&ok
            self.book[h] = [int(x) for x in (m.sum(),u.sum(),sum(self.nf[m]),sum(self.within[m]),sum(self.cross[m]),sum(self.nf[u]),sum(self.within[u]),sum(self.cross[u]))]
    def counts(self,y):
        r = np.add.reduceat(y,self.r,axis=1)
        ln = np.add.reduceat(r,self.l,axis=1)
        face = np.add.reduceat(ln,self.f,axis=1)
        across = choose(face)-np.add.reduceat(choose(ln),self.f,axis=1)
        w = choose(r)
        for d,allow in enumerate(self.short,1):
            w -= np.add.reduceat(y&allow&np.roll(y,-d,axis=1),self.r,axis=1)
        return np.add.reduceat(np.add.reduceat(w,self.l,axis=1),self.f,axis=1),across
    def score(self,y):
        w,c = self.counts(y)
        a = self.ok
        z = (w[:,a]/self.within[a]-c[:,a]/self.cross[a])*self.mass[a]
        return np.column_stack((z.sum(axis=1),w[:,a].sum(axis=1),c[:,a].sum(axis=1)))

def test():
    n = 0
    for mask in it.product([0,1],repeat=7):
        slots = [i for i,x in enumerate(mask) if x]
        t = Layout([(0,1,1,slots),(0,1,2,[2,3,4])])
        keys = [(1,k,i) for k,s in [(1,slots),(2,[2,3,4])] for i in s if i+1 in s]
        assert keys==t.keys
        Y = np.array(list(it.product([0,1],repeat=len(keys))),bool)
        w,c = t.counts(Y)
        for y,ww,cc in zip(Y,w[:,0],c[:,0]):
            a=b=0
            for (_,k,i),(_,j,r) in it.combinations([key for key,v in zip(keys,y) if v],2):
                if k!=j:b+=1
                elif r>=i+3 and set(range(i,r+2))<=set(slots):a+=1
            assert (a,b)==(ww,cc)
            n+=1
    t = Layout([(f//2,f,2*f+i,list(range(5+i))) for f in range(3) for i in range(2)])
    assert np.array_equal(t.mass,[.25,.25,.5])
    y = np.zeros((3,27),bool)
    y[0,:] = 1
    y[1,[0,3]] = 1
    y[2,[18,22]] = 1
    assert np.allclose(t.score(y)[:,0],[0,.25/4,-.5/20])
    print("tiny assignments",n)

def load(w):
    rows=[]
    for x,_ in source.layout(w):
        if x['rule']=='strict':
            assert x['usable']==list(range(x['slots'])) and x['slots']>=3
            rows.append((x['sheet'],x['side'],(x['side'],x['address'],x['kind']),x['usable']))
    return Layout(rows)

def sample(tables,stage,law):
    def stream(i):
        return np.random.Generator(np.random.PCG64([20261221,902,stage,law,i]))
    rng = stream(0)
    group = [sorted(set((f if law==1 else k) for f,k,i in t.keys)) for t in tables]
    union = {v:i for i,v in enumerate(sorted(set().union(*group)))}
    index = [np.array([union[f if law==1 else k] for f,k,i in t.keys]) for t in tables]
    r = [stream(1),stream(2)]
    out = np.empty((N,2,3))
    for a in range(0,N,50):
        active = rng.random((50,len(union)))<.25 if law else None
        for i,t in enumerate(tables):
            p = RATES[i][0]/RATES[i][1]
            y = r[i].random((50,len(t.keys))) < (4*p if law else p)
            if law:y &= active[:,index[i]]
            out[a:a+50,i] = t.score(y)
    return out

def wilson(v):
    n,k = len(v),int(sum(v))
    z = 1.96
    m = (k+z*z/2)/(n+z*z)
    d = z*sqrt(k*(n-k)/n+z*z/4)/(n+z*z)
    return [k,k/n,m-d,m+d]

def main():
    tables = [load(w) for w in ('IT','ZL')]
    report={'by_sheet':{},'summary':{},'calibration':{},'test':{},'N':N,'numpy':np.__version__}
    for i,t in enumerate(tables):
        num,den=RATES[i]
        assert len(t.keys)==den and t.ok.any()
        w = ('IT','ZL')[i]
        report['by_sheet'][w]=t.book
        v = np.sum(list(t.book.values()),axis=0).tolist()
        assert v[2]==den
        report['summary'][w] = dict(total=v,sheets=len(t.book),active=sum(x[1]>0 for x in t.book.values()),
            lines=len(t.line),active_lines=int(np.add.reduceat(np.ones_like(t.nl),t.f)[t.ok].sum()),
            expected=[v[j]*(num/den)**2 for j in (3,4,6,7)])
    report['shared'] = [len(set(f for (_,f),ok in zip(tables[0].face,tables[0].ok) if ok)&set(f for (_,f),ok in zip(tables[1].face,tables[1].ok) if ok)),
        len(set(tables[0].line)&set(tables[1].line)),len(set(tables[0].keys)&set(tables[1].keys))]
    print(report['summary'],report['shared'],flush=True)
    for law in range(2):
        x=sample(tables,0,law)
        report['calibration'][law]=np.sort(x[:,:,0],axis=0)[3800].tolist()
        print('calibrated',law,flush=True)
    q=np.max(list(report['calibration'].values()),axis=0)
    report['critical']=q.tolist()
    for law in range(3):
        x=sample(tables,1,law)
        calls=x[:,:,0]>q
        report['test'][law]=dict(rates=[wilson(v) for v in (*calls.T,calls.all(axis=1))],
                 means=x.mean(axis=0).tolist(),zero=(x[:,:,1]==0).sum(axis=0).tolist())
        print(law,report['test'][law],flush=True)
    with (ROOT/'reports/repeat_link_capacity.json').open('x') as f:json.dump(report,f,indent=2)

if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    if sys.argv[1:]==['check']:test()
    elif sys.argv[1:]==['simulate']:main()
    else:raise ValueError
