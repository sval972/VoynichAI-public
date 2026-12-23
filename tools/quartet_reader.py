"""Synthetic only. The learned paired reader uses the unchanged endpoint functions."""
from collections import Counter,defaultdict
from itertools import product
from hashlib import sha256
from random import Random
from pathlib import Path
from math import exp,fsum,log
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
for filename,pin in [('paired_cuts_math.py','bee9db4372c7dc00bdb491f6f4a2144b22b20c2892a6fe58a04beef24440f7f7'),
                     ('paired_cuts_control.py','cd86dea1aa5f706f32c30f667b80283d6b1a880cf53fc409787cd0de43c1efe9')]:
    assert sha256((ROOT/'tools'/filename).read_bytes()).hexdigest()==pin
from paired_cuts_math import fit,infer,verify,one_side
from paired_cuts_control import read,disrupt,diagonal,isolated

FAMILIES=('A','B','R')


def rng(*fields):
    return Random(int.from_bytes(sha256(repr(fields).encode('ascii')).digest(),'big'))


def dictionary(family,domain):
    table=[('a','x'),('aa','x' if family=='R' else 'y'),('b','xx')]
    if family=='B':
        table.extend([('a','yz'),('c','z')])
    width=len(table)
    blocks=15//width
    maps=[]
    for i in range(2):
        values=sorted({(j,c) for j in range(blocks) for item in table for c in item[i]})
        labels=list(range(len(values)))
        rng(domain,family,'handles',i).shuffle(labels)
        maps.append(dict(zip(values,labels)))
    third=list(range(15))
    rng(domain,family,'third').shuffle(third)
    book=[tuple(tuple(maps[i][j,c] for c in item[i]) for i in range(2))
          for j in range(blocks) for item in table]
    assert len(set(book))==len(set(third))==15
    if family!='R':
        assert len({(a[-1],b[-1]) for a,b in book})==15
    return tuple(book),tuple(third),width


def render(w,book,third):
    a,b=[],[]
    cuts=set()
    for z in w:
        c,d=book[z]
        a.extend(c)
        b.extend(d)
        cuts.add((len(a),len(b)))
    cuts.remove((len(a),len(b)))
    pair=(tuple(a),tuple(b))
    assert len(cuts)==len(w)-1
    assert tuple(map(tuple,zip(*(book[z] for z in w))))==pieces(pair,cuts)
    return pair,frozenset(cuts),tuple(third[z] for z in w)


def pieces(pair,cuts):
    offsets=[(0,0),*sorted(cuts),tuple(map(len,pair))]
    return tuple(tuple(w[u[i]:v[i]] for u,v in zip(offsets,offsets[1:])) for i,w in enumerate(pair))


def quartet(j,left,right):
    return [left+a+b+right for a,b in product(((j,j+1),(j+1,j)),((j,j+2),(j+2,j)))]


def draw(family,domain,nfit,nq,guard):
    book,third,width=dictionary(family,domain)
    def word(r,a,b):
        return tuple(r.randrange(15) for _ in range(r.randint(a,b)))
    r=rng(domain,family,'fit')
    F={}
    trials=0
    while len(F)<nfit:
        trials+=1
        assert trials<=10*nfit
        w=word(r,3,10)
        if w not in F:
            p,S,t=render(w,book,third)
            F[w]=(p,t)
    assert set().union(*map(set,F))==set(range(15))
    pairs=set(p for p,t in F.values())
    assert family=='R' or len(pairs)==len(F)
    r=rng(domain,family,'contexts')
    rows=[]
    rejected=0
    for h in range(nq):
        guard()
        j=width*(h%(15//width))
        for _ in range(1000):
            trial=quartet(j,word(r,2,4),word(r,2,4))
            answers=[render(w,book,third) for w in trial]
            P={p for p,S,t in answers}
            assert len(P)==(2 if family=='R' else 4)
            if P.isdisjoint(pairs):
                rows.append(answers)
                pairs.update(P)
                break
            rejected+=1
        else:
            raise ValueError('collision limit')
    return tuple(F.values()),rows,book,third,(trials-nfit,rejected)


def learn_third(fixed,triples,guard):
    # frozen book. Both contradictory and count-ineligible records accounted for.
    paths=read(tuple(dict.fromkeys(p for p,t in triples)),fixed,guard)
    voters=defaultdict(lambda:defaultdict(set))
    stats=Counter()
    seen=defaultdict(set)
    for p,t in triples:
        seen[p].add(t)
        n,S=paths[p]
        if n!=1:
            stats['ambiguous' if n else 'no_path']+=1
        elif len(t)!=len(S)+1:
            stats['bad_length']+=1
        else:
            stats['used']+=1
            for piece,symbol in zip(zip(*pieces(p,S)),t,strict=True):
                voters[piece][symbol].add(p)
    assert sum(stats.values())==len(triples)
    mapping={}
    for piece,options in voters.items():
        if len(options)>1:
            stats['conflict']+=1
        else:
            value,ids=next(iter(options.items()))
            if len(ids)>=2:
                mapping[piece]=value
            else:
                stats['weak']+=1
    stats['collision_pairs']=sum(len(s)>1 for s in seen.values())
    stats['mapped']=len(mapping)
    return mapping,dict(stats)


def forecast(p,n,S,mapping):
    if n==1:
        path=list(zip(*pieces(p,S)))
        if all(t in mapping for t in path):
            return tuple(mapping[t] for t in path)
    return None


def one_fit(words,guard,rounds=20):
    # Marginal EM on distinct one-tape types, no paired counts or model.
    def paths(w):
        return [(i,j,w[i:j]) for i in range(len(w)) for j in (i+1,i+2) if j<=len(w)]
    examples=[paths(w) for w in dict.fromkeys(words)]
    U=sorted({s for E in examples for i,j,s in E})
    wt={t:1/len(U) for t in U}
    for _ in range(rounds):
        guard()
        total=Counter()
        support=Counter()
        for edges in examples:
            n=edges[-1][1]
            f=[1.]+[0.]*n
            b=[0.]*n+[1.]
            for i,j,t in edges:
                f[j]+=f[i]*wt[t]
            for i,j,t in reversed(edges):
                b[i]+=b[j]*wt[t]
            assert f[n]>0 and abs(b[0]/f[n]-1)<1e-9
            uses=Counter()
            for i,j,t in edges:
                uses[t]+=min(1.,f[i]*wt[t]*b[j]/f[n])
            for t,z in uses.items():
                total[t]+=z
                support[t]+=min(1.,z)
        denom=fsum(total.values())
        wt={u:max(z,sys.float_info.min)/denom for u,z in total.items()}
    keep={u for u in U if support[u]>=2.}
    norm=fsum(wt[u] for u in keep)
    return {u:wt[u]/norm for u in keep}


def all_lengths(w,D):
    # Return unique division or abstain, grouped by number of units.
    cuts=[{} for _ in range(len(w)+1)]
    cuts[0][0]=(1,frozenset())
    for j in range(1,len(w)+1):
        for i in range(max(0,j-2),j):
            if w[i:j] in D:
                for k,(m,S) in cuts[i].items():
                    prev=cuts[j].get(k+1,(0,None))[0]
                    cuts[j][k+1]=(m+prev,S|{j})
    return {k:(n,S-{len(w)} if n==1 else frozenset()) for k,(n,S) in cuts[-1].items()}


def solo(train,queries,oracle,guard):
    # True count, where granted, is looked up by the grader only.
    D=one_fit(train,guard)
    pred={}
    for w in set(queries):
        options=all_lengths(w,D)
        n=sum(r[0] for r in options.values())
        pred[w]={'count':all_lengths(w,oracle),'fewest':one_side(w,oracle),
                 'shortest':one_side(w,oracle,True),
                 'learned':next(iter(options.values())) if n==1 else (n,frozenset()),
                 'learned_fewest':one_side(w,D)}
    return pred,[len(oracle),len(D),len(set(D)&oracle)]


def shuffled_unique(values,seed):
    # No family tag, group, context, order, length or multiplicity accompanies an example.
    V=sorted(set(values))
    rng(*seed).shuffle(V)
    return tuple(V)


def train_pairs(F,guard):
    learned,info,_=fit(F,guard=guard)
    assert not isolated(F)
    return frozenset(learned),info


def test():
    def nothing():pass
    count=0
    for fam in FAMILIES:
        D,third,w=dictionary(fam,'tiny')
        for j in range(0,15,w):
            for u,v in product(range(w),repeat=2):
                rows=[render(key,D,third) for key in quartet(j,(j+u,),(j+v,))]
                assert len(set(s for p,s,t in rows))==4 and len(set(t for p,s,t in rows))==4
                assert len(set(p for p,s,t in rows))==(2 if fam=='R' else 4)
                for i in range(2):
                    groups=defaultdict(set)
                    for p,s,t in rows:
                        groups[p[i]].add(frozenset(q[i] for q in s))
                        assert all_lengths(p[i],{c[i] for c in D})[len(t)][0]>=2
                    assert len(groups)==(1 if fam=='R' and i else 2)
                    assert all(len(options)==2 for options in groups.values())
                for p,s,t in rows:
                    n,C=infer(p,D)
                    assert (n,C)==verify(p,D)
                    if fam=='R':
                        assert n>=2 and C<s
                    else:
                        assert (n,C)==(1,s)
                    count+=1
        if fam=='B':
            assert D[1][0][0]==D[3][0][0] and D[1][1][0]==D[3][1][0]
            assert tuple(map(len,D[1]))!=tuple(map(len,D[3]))
        for word in product(range(w),repeat=3):
            p,S,t=render(word,D,third)
            direct=[(r,s) for m in range(2,5) for r in product(range(w),repeat=m)
                    if (s:=render(r,D,third))[0]==p]
            n,cuts=infer(p,D)
            assert n==len(direct) and cuts==frozenset.intersection(*(s[1] for r,s in direct))
    examples=[(1,2,1),(2,1),(2,1,1),(1,1,2)]
    def paths(w):
        if not w:
            yield ()
        for i in (1,2):
            if len(w)>=i:
                for rest in paths(w[i:]):
                    yield (w[:i],)+rest
    opts=[list(paths(w)) for w in examples]
    units=set(u for traces in opts for t in traces for u in t)
    from math import prod
    wt={u:1/len(units) for u in units}
    for _ in range(20):
        counts,support=Counter(),Counter()
        for ts in opts:
            per=Counter()
            q=[prod(wt[z] for z in t) for t in ts]
            for t,p in zip(ts,q):
                for z in t:
                    per[z]+=p/sum(q)
            counts.update(per)
            support.update({u:min(v,1.) for u,v in per.items()})
        wt={u:v/sum(counts.values()) for u,v in counts.items()}
    assert set(one_fit(examples,nothing))=={z for z,v in support.items() if v>=2}
    # Independent direct EM check of the unchanged two-tape fit. All paths,
    # including repeated units, recomputed from the length permissions alone.
    def enumerate_pairs(a,b):
        if not a and not b:
            yield ()
        for i,j in ((1,1),(1,2),(2,1)):
            if len(a)>=i and len(b)>=j:
                for tail in enumerate_pairs(a[i:],b[j:]):
                    yield ((a[:i],b[:j]),)+tail
    F=[((1,)*3,(2,)*3),((1,)*2,(2,)*3),((1,1),(2,2)),((1,2),(2,3))]
    V=[list(enumerate_pairs(*p)) for p in F]
    pool=set(u for ts in V for path in ts for u in path)
    weights={u:1/len(pool) for u in pool}
    learned,meta,trace=fit(F+[F[0]],trace=True)
    for observed in trace:
        uses=Counter()
        capped=Counter()
        for ts in V:
            scores=[prod(weights[u] for u in path) for path in ts]
            one=Counter()
            for path,mass in zip(ts,scores):
                for u in path:
                    one[u]+=mass/sum(scores)
            uses.update(one)
            capped.update({u:min(1.,z) for u,z in one.items()})
        assert set(observed)==pool and all(abs(uses[u]-observed[u])<1e-10 for u in pool)
        weights={u:z/sum(uses.values()) for u,z in uses.items()}
    assert set(learned)=={u for u,z in capped.items() if z>=2}
    def rename(p):
        return tuple(tuple((x+4+i)%7 for x in word) for i,word in enumerate(p))
    assert {rename(t):v for t,v in learned.items()}==fit(list(map(rename,F)))[0]
    assert not fit([F[0]]*10)[0]
    p=((1,),(2,))
    q=((1,1),(2,2))
    assert not learn_third({p},[(p,(1,)),(p,(1,))],nothing)[0]
    mapped,stats=learn_third({p},[(p,(1,)),(q,(1,1)),(q,(2,1)),(q,(2,))],nothing)
    assert not mapped and stats['conflict']==stats['bad_length']==stats['collision_pairs']==1
    print('balanced and ambiguity checks',count,'plus exhaustive triples, EM and votes')


if __name__=='__main__':
    assert __debug__
    test()
