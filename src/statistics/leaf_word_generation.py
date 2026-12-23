"""Open whole-spelling laws with separate borrowing of shape and within-shape identity."""
from collections import Counter,defaultdict
from math import fsum, log2
from src.statistics import leaf_pairing as parent

STRENGTHS=(0.,1/16,1/4,1/2,3/4)
MODELS=("BASE","SHAPE","IDENTITY")
SHAPE=lambda w:(len(w),w[0],w[-1])


def collect(ledger,profile,leaves,v):
    result={(g,side):[] for g in leaves for side in ("r","v")}
    if v=="FG_FSG":
        rows=((r["group"],*r["key"],r) for r in ledger if r["disposition"]=="ACCEPT")
    else:
        rows=((r["group"],r["page"],r["locus"],r) for r in profile["views"][v]["frames"])
    for g,p,k,r in rows:
        if g not in leaves or p not in (g+"r",g+"v") or (p,k)==parent.MASKED:continue
        words=r["words"] if v=="FG_FSG" else r["text"].split(" ")
        result[g,p[-1]].append((k,words))
    for (g,s),rows in result.items():
        ordered=[ws for k,ws in sorted(rows,key=lambda kv:kv[0])]
        assert {w for ws in ordered for w in ws}==leaves[g][1+int(s=="v")]
        result[g,s]=ordered
    return result


class Stock:
    def __init__(self,words):
        self.words=tuple(words)
        self.counts=Counter(self.words)
        self.by_shape=defaultdict(list)
        for w in self.words:self.by_shape[SHAPE(w)].append(w)
        self.n=len(self.words)
        assert self.n


class Background(Stock):
    def __init__(self,words,alphabet):
        super().__init__(words)
        self.alphabet=alphabet
        assert len(set(alphabet))==len(alphabet) and all(set(w)<=set(alphabet) for w in self.counts)
        self.lengths=Counter(map(len,self.words))
        self.first=Counter(w[0] for w in self.words)
        self.last=Counter(w[-1] for w in self.words if len(w)>1)
        self.middle=Counter()
        self.transition=defaultdict(Counter)
        for w in self.words:
            for a,b in zip(w,w[1:-1]):
                self.transition[a][b]+=1
                self.middle[b]+=1
        self.words_per_shape={s:len(set(ws)) for s,ws in self.by_shape.items()}
        # A finite alphabet with one pseudo-observation per letter.
        def smooth(book):
            return [(book[c]+1)/(book.total()+len(alphabet)) for c in alphabet]
        self.first_p=dict(zip(alphabet,smooth(self.first)))
        self.last_p=dict(zip(alphabet,smooth(self.last)))
        middle_p=dict(zip(alphabet,smooth(self.middle)))
        self.trans_p={}
        for a in alphabet:
            c=self.transition[a]
            mass=max(1,len(c))
            self.trans_p[a]={b:(c[b]+mass*middle_p[b])/(c.total()+mass) for b in alphabet}
        self.first_weights=tuple(self.first_p.values())
        self.last_weights=tuple(self.last_p.values())
        self.trans_weights={c:tuple(row.values()) for c,row in self.trans_p.items()}

    def probability(self,w):
        n,a,z=s=SHAPE(w)
        if not set(w)<=set(self.alphabet):raise ValueError("outside fixed native alphabet")
        length=(self.lengths[n]+len(self.lengths)*2.**(-n))/(self.n+len(self.lengths))
        base=length*self.first_p[a]*(self.last_p[z] if n>1 else 1)
        shape_count=len(self.by_shape.get(s,()))
        classes=len(self.words_per_shape)
        ps=(shape_count+classes*base)/(self.n+classes)
        spell=1.
        for x,y in zip(w,w[1:-1]):spell*=self.trans_p[x][y]
        distinct=self.words_per_shape.get(s,0)
        pi=(self.counts[w]+distinct*spell)/(shape_count+distinct) if shape_count else spell
        assert 0<ps<=1 and 0<pi<=1+1e-14
        return ps,pi

    def draw_shape(self,rng):
        if rng.random()<self.n/(self.n+len(self.words_per_shape)):
            return SHAPE(rng.choice(self.words))
        if rng.random()<self.n/(self.n+len(self.lengths)):
            n=len(rng.choice(self.words))
        else:
            n=1
            while rng.random()<.5:n+=1
        a=rng.choices(self.alphabet,self.first_weights)[0]
        z=rng.choices(self.alphabet,self.last_weights)[0] if n>1 else a
        return n,a,z

    def draw_interior(self,s,rng):
        n,a,z=s
        if n<=2:return a if n==1 else a+z
        observed=self.by_shape.get(s,())
        if observed and rng.random()<len(observed)/(len(observed)+self.words_per_shape[s]):
            return rng.choice(observed)
        result=[a]
        for _ in range(n-2):
            result.append(rng.choices(self.alphabet,self.trans_weights[result[-1]])[0])
        result.append(z)
        return "".join(result)


def components(base,donor,w):
    ps,pi=base.probability(w)
    s=SHAPE(w)
    n=len(donor.by_shape.get(s,()))
    ds=n/donor.n
    discount=n/(n+4)
    di=donor.counts[w]/n if n else 0
    return ps,pi,ds,di,discount


def log_mean_power(bits):
    m=max(bits)
    return m+log2(fsum(2.**(b-m) for b in bits)/len(bits))


def evidence(base,donor,targets,audit=False):
    counts=Counter(targets)
    totals=[]
    baseline=0.
    for c in (0,1):
        sums=[0.]*len(STRENGTHS)
        for w,n in counts.items():
            ps,pi,ds,di,discount=components(base,donor,w)
            p,d,scale=(ps,ds,1.) if c==0 else (pi,di,discount)
            baseline+=n*log2(p)
            for k,lam in enumerate(STRENGTHS):
                sums[k]+=n*log2(1-lam*scale+lam*scale*d/p)
        result=log_mean_power(sums)
        if audit:
            # Sequential predictive mixture of normalized model probabilities, independently updated.
            weights=[1/len(STRENGTHS)]*len(STRENGTHS)
            check=0.
            for w in targets:
                ps,pi,ds,di,discount=components(base,donor,w)
                p,d,scale=(ps,ds,1.) if c==0 else (pi,di,discount)
                probs=[(1-lam*scale)*p+lam*scale*d for lam in STRENGTHS]
                pred=fsum(a*b for a,b in zip(weights,probs))
                check+=log2(pred/p)
                weights=[a*b/pred for a,b in zip(weights,probs)]
            assert abs(result-check)<1e-7
        totals.append(result)
    return [baseline/len(targets),*[x/len(targets) for x in totals]]


def generate(base,donor,sizes,model,rng):
    ls=rng.choice(STRENGTHS) if model!="BASE" else 0.
    li=rng.choice(STRENGTHS) if model=="IDENTITY" else 0.
    rows=[]
    for n in sizes:
        row=[]
        for _ in range(n):
            s=SHAPE(rng.choice(donor.words)) if ls and rng.random()<ls else base.draw_shape(rng)
            candidates=donor.by_shape.get(s,())
            strength=li*len(candidates)/(len(candidates)+4)
            w=rng.choice(candidates) if strength and rng.random()<strength else base.draw_interior(s,rng)
            assert SHAPE(w)==s
            row.append(w)
        rows.append(row)
    return rows


def diagnostics(rows,base,donor,audit=False):
    known=new=eq=sub=adj=words=pairs=links=0
    for row in rows:
        n=len(row);words+=n;pairs+=n*(n-1)//2;links+=max(0,n-1)
        known+=sum(w in donor.counts for w in row);new+=sum(w not in base.counts for w in row)
        def neighboring(a,b):
            return a!=b and len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1
        adj+=sum(a==b or neighboring(a,b) for a,b in zip(row,row[1:]))
        if audit:
            for j,b in enumerate(row):
                for a in row[:j]:
                    eq+=a==b
                    sub+=neighboring(a,b)
        else:
            freq=Counter(row)
            eq+=sum(k*(k-1)//2 for k in freq.values())
            bins=defaultdict(list)
            for w,k in freq.items():
                for i in range(len(w)):bins[i,w[:i],w[i+1:]].append(k)
            for ks in bins.values():sub+=(sum(ks)**2-sum(k*k for k in ks))//2
    assert words and pairs and links
    return [known,new,eq,sub,adj,words,pairs,links]
