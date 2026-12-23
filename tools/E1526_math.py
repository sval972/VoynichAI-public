"""Exact page-cell allocation means; no native I/O."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product, permutations
from random import Random
from tools import E1368 as pair


def flag(w): return int(w.startswith('q'))+2*int(w.endswith('y'))
def role(j,n): return 'TAIL_FIRST' if j==0 else 'TAIL_LAST' if j==n-1 else 'BODY'
def key(w,j,n): return len(w),flag(w),role(j,n)


def geometry(words):
    ns=Counter(map(len,words));edges=Counter(tuple(sorted((len(a),len(b)))) for a,b in zip(words,words[1:]))
    return {k:(v,ns[k[0]]*(ns[k[0]]-1)//2 if k[0]==k[1] else ns[k[0]]*ns[k[1]]) for k,v in edges.items() if k[1]-k[0]<=1}


def inventory(words,audit):
    pools=defaultdict(Counter)
    for w in words:pools[len(w)][w]+=1
    ans=F()
    for (a,b),(edges,den) in geometry(words).items():
        hits=pair.substitutes(pools[a],audit) if a==b else pair.indels(pools[a],pools[b],audit)
        ans+=edges*F(hits,den)
    assert 0<=ans<=len(words)-1
    return ans


class Pool:
    def __init__(self,rows,unit,audit):
        self.cells=defaultdict(Counter);self.audit=audit;self.cache={};self.same={}
        for row,words in rows:
            for j,w in enumerate(words):self.cells[(row[unit],*key(w,j,len(words)))][w]+=1

    def probability(self,c,d):
        if c>d:c,d=d,c
        if (c,d) in self.cache:return self.cache[c,d]
        a,b=self.cells[c],self.cells[d];n,m=a.total(),b.total()
        den=n*(n-1)//2 if c==d else n*m
        assert den>0
        if abs(c[1]-d[1])>1:hits=0
        elif c[1]==d[1]:
            def sub(k):
                if k not in self.same:self.same[k]=pair.substitutes(self.cells[k],self.audit)
                return self.same[k]
            hits=sub(c) if c==d else pair.substitutes(a+b,self.audit)-sub(c)-sub(d)
        else:hits=pair.indels(a,b,self.audit) if c[1]<d[1] else pair.indels(b,a,self.audit)
        assert 0<=hits<=den
        self.cache[c,d]=F(hits,den)
        return self.cache[c,d]

    def expected(self,row,words,unit):
        positions=Counter((row[unit],*key(w,j,len(words))) for j,w in enumerate(words));bins=defaultdict(list)
        for c,n in positions.items():bins[c[1]].append((c,n))
        ans=F()
        for (a,b),(edges,den) in geometry(words).items():
            total=F();covered=0
            pairs=combinations(bins[a],2) if a==b else product(bins[a],bins[b])
            for (c,n),(d,m) in pairs:
                total+=n*m*self.probability(c,d);covered+=n*m
            if a==b:
                for c,n in bins[a]:
                    if n>1:total+=(n*(n-1)//2)*self.probability(c,c);covered+=n*(n-1)//2
            assert covered==den
            ans+=edges*total/den
        return ans


def specs(rows):
    cells=defaultdict(list)
    for i,(row,words) in enumerate(rows):
        for j,w in enumerate(words):cells[(row['page'],*key(w,j,len(words)))].append((i,j))
    return sorted(cells.items())


def allocate(rows,cells,seed,audit):
    rng=Random(seed);out=[list(ws) for _,ws in rows];plans=[]
    for c,slots in cells:
        ids=list(range(len(slots)))
        if audit:
            for j in range(len(ids)-1,0,-1):
                k=rng.randrange(j+1);ids[j],ids[k]=ids[k],ids[j]
        else:rng.shuffle(ids)
        for (i,j),donor in zip(slots,ids,strict=True):
            di,dj=slots[donor];w=rows[di][1][dj];assert (rows[i][0]['page'],*key(w,j,len(out[i])))==c;out[i][j]=w
        plans.append(ids)
        assert sorted(ids)==list(range(len(slots)))
        assert Counter(out[i][j] for i,j in slots)==Counter(rows[i][1][j] for i,j in slots)
    return out,plans


def score(values,junctions):return sum((1000*values[g]/junctions[g] for g in sorted(junctions)),F())/len(junctions)
def ranks(actual,refs):return dict(upper=str(F(1+sum(x>=actual for x in refs),len(refs)+1)),lower=str(F(1+sum(x<=actual for x in refs),len(refs)+1)))


def selfcheck():
    cases=[(['aa','ab','aa','ab'],['ab','aa','bb','aa']),(['aa','aaa','aa','ab'],['ab','aab','ab','aa']),(['qa','aa','ay','qy'],['qb','ab','by','qy']),(['a','aaaa','a','aa'],['b','aaab','b','ab'])]
    count=0
    for xs,ys in cases:
        rows=[(dict(page='p',group='g'),xs),(dict(page='p',group='g'),ys)];cells=specs(rows)
        pp=[Pool(rows,'page',a) for a in (False,True)];means=[[p.expected(r,w,'page') for r,w in rows] for p in pp];assert means[0]==means[1]
        sums=[F(),F()];allocations=0
        for choices in product(*(list(permutations(range(len(slots)))) for _,slots in cells)):
            out=[list(xs),list(ys)]
            for (_,slots),ids in zip(cells,choices,strict=True):
                for (i,j),k in zip(slots,ids,strict=True):di,dj=slots[k];out[i][j]=rows[di][1][dj]
            for i,ws in enumerate(out):
                x=inventory(ws,False);assert x==inventory(ws,True)==pair.prior.line_counts(['FIRST']+ws,True)[2];sums[i]+=x
            allocations+=1
        assert [v/allocations for v in sums]==means[0];count+=allocations
        gp=Pool(rows,'group',False)
        for (r,w),m in zip(rows,means[0],strict=True):
            l=inventory(w,False);g=gp.expected(r,w,'group');assert l-g==(l-m)+(m-g)
        for seed in range(20):assert allocate(rows,cells,seed,False)==allocate(rows,cells,seed,True)
    assert ranks(F(1),[F(1),F(0),F(2)])==dict(upper='3/4',lower='3/4')
    assert score({'a':F(1),'b':F(2)},{'a':2,'b':8})==375
    return dict(exhaustive_labeled_allocations=count,independent_pair_hits=True,without_replacement=True,duplicate_crossrole_words=True,indel_runs_and_impossible_lengths=True,exact_page_mean=True,exact_decomposition=True,permutation_replay=True,cell_invariants=True,equal_group_weight=True,inclusive_ties=True)
