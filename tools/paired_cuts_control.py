"""Invented controls and separate creation, endpoint inference and grading functions."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations,product
import sys,time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from paired_cuts_math import infer,verify,isolated,fit,one_side


def tag(*items):
    return sha256(repr(('paired-cut-v1',)+items).encode('utf8')).digest()


def make(train,test,lang,arm):
    counts=Counter(''.join(train))
    known=sorted(counts,key=lambda x:(-counts[x],ord(x)))
    extras=sorted(set(''.join(test))-set(known))
    symbols=known+extras
    L={x:(x,) for x in symbols}
    R=L.copy()
    if arm!='literal':
        for i in range(0,len(known)-3,4):
            a,b,c,d=known[i:i+4]
            L[c]=R[a]=(c,a)
            L[d]=R[b]=(c,b)
            R[c],R[d]=(a,),(b,)
            if arm=='merge':
                L[b]=R[d]=(a,)
    # Disjoint opaque handle spaces, with no dependence on the other's mapping.
    def relabel(table,role):
        handles={x:int.from_bytes(tag(lang,arm,role,x)[:16],'big') for x in symbols}
        assert len(set(handles.values()))==len(symbols)
        return {x:tuple(handles[z] for z in table[x]) for x in symbols}
    U,V=relabel(L,0),relabel(R,1)
    # Regenerate using only rank, not the constructed mapping.
    for i,x in enumerate(symbols):
        for side,values in enumerate((U,V)):
            pattern=[i]
            base=i-i%4
            if arm!='literal' and base+4<=len(known):
                pattern=([0],[1],[2,0],[2,1])[(i%4+2*side)%4]
                if arm=='merge' and pattern==[1]:
                    pattern=[0]
                pattern=[base+j for j in pattern]
            assert values[x]==tuple(int.from_bytes(tag(lang,arm,side,symbols[j])[:16],'big') for j in pattern)
    code={x:(U[x],V[x]) for x in symbols}
    invert={v:k for k,v in code.items()}
    assert len(invert)==len(code) and set(t for u,v in invert for t in u).isdisjoint(t for u,v in invert for t in v)
    # No two true pieces can be prefixes of one another simultaneously.
    prefixes=defaultdict(list)
    for a,b in invert:
        prefixes[a[0],b[0]].append((a,b))
    for block in prefixes.values():
        for (u,v),(s,t) in product(block,repeat=2):
            if u[:len(s)]==s and v[:len(t)]==t:
                assert (u,v)==(s,t)
    def encode(w):
        l,r=[],[]
        gold=set()
        for x in w:
            u,v=code[x]
            l.extend(u)
            r.extend(v)
            gold.add((len(l),len(r)))
        gold.remove((len(l),len(r)))
        l,r=tuple(l),tuple(r)
        i=j=0
        reverse=[]
        while i<len(l) and j<len(r):
            match=[(u,v) for u,v in prefixes[l[i],r[j]] if l[i:i+len(u)]==u and r[j:j+len(v)]==v]
            assert len(match)==1
            u,v=match[0]
            reverse.append(invert[u,v])
            i+=len(u)
            j+=len(v)
        assert ''.join(reverse)==w and i==len(l) and j==len(r)
        return (l,r),frozenset(gold)
    F=[encode(w)[0] for w in train]
    T=[encode(w) for w in test]
    assert len(set(F))==len(set(train))
    held={}
    seen=set(F)
    for p,g in T:
        if p not in seen:
            held[p]=g
    assert len(held)==len(set(test)-set(train))
    fitbook={code[x] for x in known}
    assert fitbook<=set(invert)
    return F,T,held,fitbook,set(invert),len(extras)


def disrupt(pairs,salt):
    pairs=tuple(pairs)
    groups=defaultdict(set)
    for a,b in pairs:
        groups[len(b)].add(b)
    mapping={}
    for group in groups.values():
        order=sorted(group,key=lambda b:tag(salt,b))
        assert len(set(tag(salt,b) for b in order))==len(order)
        for i,b in enumerate(order):
            mapping[b]=order[(i+1)%len(order)]
    result=[(a,mapping[b]) for a,b in pairs]
    assert len(set(mapping.values()))==len(mapping)
    assert all(len(a)==len(c) and len(b)==len(d) for (a,b),(c,d) in zip(pairs,result))
    assert sorted(Counter(pairs).values())==sorted(Counter(result).values())
    return result


def read(pairs,book,guard):
    out={}
    for z,pair in enumerate(pairs):
        if z%128==0:
            guard()
        r=infer(pair,book)
        assert r==verify(pair,book)
        out[pair]=r
    return out


def diagonal(pairs,seen):
    return {p:((1,frozenset((i,i) for i in range(1,len(p[0]))))
             if len(p[0])==len(p[1]) and all(set(w)<=s for w,s in zip(p,seen)) else (0,frozenset()))
            for p in pairs}


def score(truth,pred):
    c=Counter(total=len(truth))
    for p,S in truth.items():
        n,C=pred[p]
        c['paths']+=int(n>0)
        c['ambiguous']+=int(n>1)
        c['exact']+=int(n==1 and S==C)
        c['wrong']+=int(n==1 and S!=C)
        c['true']+=len(S)
        c['cuts']+=len(C)
        c['hits']+=len(S&C)
    assert c['paths']==c['exact']+c['wrong']+c['ambiguous']<=c['total']
    assert c['hits']<=min(c['cuts'],c['true'])
    return dict(c)


def test():
    from random import Random
    from math import prod
    assert __debug__
    # Independent exhaustive segmentation over a small paired alphabet.
    def paths(a,b,book):
        if not a and not b:
            yield ()
        for x,y in book:
            if a.startswith(x) and b.startswith(y):
                for rest in paths(a[len(x):],b[len(y):],book):
                    yield ((x,y),)+rest
    def cuts(path):
        i=j=0
        S=set()
        for x,y in path[:-1]:
            i+=len(x)
            j+=len(y)
            S.add((i,j))
        return S
    units=[(x,y) for x in ('a','b','aa') for y in ('x','y','xx') if min(len(x),len(y))==1]
    count=0
    for size in range(1,4):
        for part in combinations(units,size):
            book=set(part)
            records=set(book)
            records.update((a+x,b+y) for (a,b),(x,y) in product(book,repeat=2))
            assert isolated(records)==book
            for pair in records|{('aaa','xxx'),('aaa','xxxx'),('bb','x')}:
                solutions=list(paths(*pair,book))
                expected=(len(solutions),set.intersection(*map(cuts,solutions)) if solutions else set())
                assert infer(pair,book)==expected==verify(pair,book)
                count+=1
    assert infer(('aaa','xxx'),{('aa','x'),('a','xx')})==(2,set())
    assert not isolated([('ab','xyz')])
    assert infer(('ab','xyz'),{('a','x'),('b','yz')})==(1,{(1,1)})
    assert infer(('ab','xyz'),{('a','xy'),('b','z')})==(1,{(1,2)})
    assert infer(('aaa','xxx'),{('a','x')})==(1,{(1,1),(2,2)})
    assert infer(('aa','xx'),{('a','x')})==(1,{(1,1)})
    # The unrestricted enumerator, unlike the reader, can allow (2,2).
    assert [cuts(p) for p in paths('aa','xx',{('aa','xx')})]==[set()]
    # Compute EM from explicit complete paths for a tiny batch.
    records=[('aaa','xxx'),('aa','xxx'),('aa','xx'),('a','x'),('a','x')]
    all_paths=[list(paths(*p,units)) for p in dict.fromkeys(records)]
    offered=set(u for traces in all_paths for trace in traces for u in trace)
    weights={u:1/len(offered) for u in offered}
    book,_,H=fit(records,trace=True)
    for v in H:
        totals=Counter()
        capped=Counter()
        for choices in all_paths:
            products=[prod(weights[u] for u in trace) for trace in choices]
            per=Counter()
            for trace,p in zip(choices,products):
                for u in trace:
                    per[u]+=p/sum(products)
            totals.update(per)
            capped.update({u:min(1,z) for u,z in per.items()})
        assert set(v)==offered and all(abs(v[u]-totals[u])<1e-10 for u in offered)
        weights={u:z/sum(totals.values()) for u,z in totals.items()}
    assert set(book)=={u for u,z in capped.items() if z>=2}
    assert not fit([('aa','xx')]*5)[0]
    assert one_side('aaa',{'a','aa'})==(2,set())
    assert one_side('aaaa',{'a','aa'})==(1,{2})
    assert one_side('aaa',{'a','aa'},True)==(1,{1,2})
    assert one_side('abc',{'a'})==(0,set())
    for arm in ('literal','expand','merge'):
        F,T,held,D,A,n=make(list('abcdef')+['aaaa','fba','aca'],['aba','aba','aca','fa','az'],'fixture',arm)
        assert len(held)==3 and len(D)==6 and n==1 and isolated(F)==D
        assert score(held,read(held,A,lambda:None))['exact']==3
        assert score(held,read(held,D,lambda:None))['exact']==2
        rename=lambda p:tuple(tuple(11-z for z in w) for w in p)
        first=fit(F)[0]
        second=fit(list(map(rename,F)))[0]
        assert {rename(t):z for t,z in first.items()}==second
        assert all(infer(p,first)==infer(rename(p),second) for p in held)
        assert len(disrupt(F,'check'))==len(F)
    print('invented paths',count,'EM, pruning, assignments and renaming pass')
    rng=Random(811)
    data=[''.join(rng.choices('abcdefghijklmnopqrstuvwx',k=rng.randrange(3,11))) for _ in range(1000)]
    F=make(data,[],'pilot','merge')[0]
    start=time.process_time()
    for pairs in (F,disrupt(F,'pilot')):
        print(fit(pairs)[1])
    print('synthetic pilot CPU',time.process_time()-start)


if __name__=='__main__':
    test()
