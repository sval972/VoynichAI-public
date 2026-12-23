"""Unordered mathematical reader and independent exhaustive length verifier. No file I/O."""
from itertools import product, permutations
from time import process_time
from free_hull_invented import collision
from free_hull_verify import uniquely_decodable


def vocabulary():
    v={}
    for i in range(1,31):
        t,u=divmod(i,10)
        endings={(1,)*(u//5)+(0,)*(u%5)}
        if u in (4,9):endings.add((0,1 if u==4 else 2))
        for r in endings:v[(2,)*t+r]=i
    assert len(v)==36
    return v


def extend(w,p,k):
    if not p:
        if not w:yield k
        return
    i=p[0]
    if k[i]:
        if w.startswith(k[i]):yield from extend(w[len(k[i]):],p[1:],k)
    else:
        for j in range(1,len(w)-len(p)+2):
            if w[:j] not in k:
                yield from extend(w[j:],p[1:],k[:i]+(w[:j],)+k[i+1:])


def direct(S,guard):
    # Fit each omitted set independently, never checking the omitted field until after fit.
    v=vocabulary()
    out={}
    for skip in [None,*sorted(S)]:
        found=out[skip]=set()
        for d in (1,-1):
            states={('','','')}
            for w in sorted(S-{skip},key=lambda x:(len(x),x)):
                guard(len(states)*len(v))
                states={z for k in states for p in v if len(p)<=len(w)
                        for z in extend(w,p[::d],k)}
                assert len(states)<=10000
                if not states:break
            for k in states:
                if collision(set(k)-{''}) is None:found.add((d,k))
    return out


def independent(S,guard):
    # Different vocabulary generator. Match by cutting tapes at all candidate lengths.
    v={}
    for row in [('','I','II','III','IV','V','VI','VII','VIII','IX'),
                ('','I','II','III','IIII','V','VI','VII','VIII','VIIII')]:
        for t in range(3):
            for i,r in enumerate(row):
                if t+i:v['X'*t+r]=10*t+i
    v['XXX']=30
    patterns={tuple('IVX'.index(c) for c in w):n for w,n in v.items()}
    assert patterns==vocabulary()
    out={s:set() for s in [None,*sorted(S)]}
    n=max(map(len,S))
    for lens in product(range(n+1),repeat=3):
        bylen={}
        for p in patterns:
            if all(lens[i] for i in p):
                bylen.setdefault(sum(lens[i] for i in p),[]).append(p)
        if sum(len(w) not in bylen for w in S)>1:continue
        for d in (1,-1):
            domains=[]
            for w in sorted(S):
                opts=set()
                for p in bylen.get(len(w),()):
                    tape=w[::d]
                    start=0
                    k=['','','']
                    for i in p:
                        piece=tape[start:start+lens[i]][::d]
                        if k[i] and k[i]!=piece:break
                        k[i]=piece
                        start+=lens[i]
                    else:opts.add(tuple(k))
                domains.append((len(opts),w,opts))
                if not opts and sum(c==0 for c,_,_ in domains)>1:break
            if len(domains)!=len(S):continue
            states={(('','',''),None)}
            for count,w,opts in sorted(domains):
                guard(len(states)*(count+1))
                nxt={(k,w) for k,s in states if s is None}
                for k,s in states:
                    for a in opts:
                        if all(not x or not y or x==y for x,y in zip(k,a)):
                            nxt.add((tuple(x or y for x,y in zip(k,a)),s))
                states=nxt
                assert len(states)<=10000
                if not states:break
            for k,s in states:
                if tuple(map(len,k))!=lens:continue
                book=[x for x in k if x]
                if len(set(book))==len(book) and uniquely_decodable(book):
                    out[s].add((d,k))
    return out


def predict(S,guard):
    assert isinstance(S,frozenset) and S and all(S)
    assert len(S)<=36 and max(map(len,S))<=16
    models=direct(S,guard)
    assert models==independent(S,guard)
    v=vocabulary()
    possible={w:{} for w in S}
    for skip,books in models.items():
        for d,k in books:
            lookup={''.join(k[i] for i in p[::d]):n for p,n in v.items() if all(k[i] for i in p)}
            assert (S-{skip})<=lookup.keys()
            for w in S:
                # Independent replay by consuming the encoded pieces.
                def parses(rest):
                    if not rest:
                        yield ()
                        return
                    for i,x in enumerate(k):
                        if x and rest.startswith(x):
                            for tail in parses(rest[len(x):]):yield (i,)+tail
                votes=[v.get(p[::d]) for p in parses(w)]
                assert len(votes)<=1 and (votes or [None])[0]==lookup.get(w)
                possible[w].setdefault(skip,set()).add(lookup.get(w))
    def call(votes):
        return next(iter(votes)) if len(votes)==1 else None
    clean={w:call(t.get(None,set())) for w,t in possible.items()}
    robust={w:call(set().union(*t.values())) if w in t else None for w,t in possible.items()}
    assert all(not robust[w] or not clean[w] or robust[w]==clean[w] for w in S)
    return clean,robust,(len(models[None]),sum(map(len,models.values())),sum(not z for z in models.values()))


def singleton(w):
    # Two explicit counterbooks. Emissions of equal length in each book.
    a,b=(c*len(w) for c in [chr(0xE000),chr(0xE001)])
    assert w and w not in (a,b) and uniquely_decodable([a,b,w])
    assert vocabulary()[(0,)]==1 and vocabulary()[(1,)]==5
    return None


def budget(seconds,limit):
    start=process_time()
    total=0
    def guard(n=0):
        nonlocal total
        total+=n
        if total>limit or process_time()-start>=seconds:raise TimeoutError
        return total
    return guard


def tests():
    g=budget(25,5000000)
    pool=('a','b','aa','ab','ba','bb')
    # Independent exhaustive training with partial books over a tiny complete substring domain.
    for S in [frozenset(['aa','b']),frozenset(['a','ab','b','ba']),frozenset(['aa','ab','bb'])]:
        exact={s:set() for s in [None,*S]}
        for k in product(('',)+pool,repeat=3):
            B=set(k)-{''}
            if len(B)!=sum(map(bool,k)) or not uniquely_decodable(B):continue
            for d in [1,-1]:
                z={''.join(k[i] for i in p[::d]):p for p in vocabulary() if all(k[i] for i in p)}
                for remove in exact:
                    keep=S-{remove}
                    if keep<=z.keys() and {k[i] for w in keep for i in z[w]}==B:
                        exact[remove].add((d,k))
        assert exact==direct(S,g)==independent(S,g)
    for k in [('a','b','c'),('q','qr','qs')]:
        for d in [1,-1]:
            W={''.join(k[i] for i in p[::d]):n for p,n in vocabulary().items()}
            assert len(W)==36
            clean,robust,_=predict(frozenset(W),g)
            assert clean==robust==W
            outlier=frozenset(W)-{next(iter(W))}|{'!'}
            c,r,_=predict(outlier,g)
            assert not any(c.values()) and not r['!']
            # Only omitting ! fits. Other types have empty own-exclusion support.
            assert not any(r.values())
    assert singleton('x') is None
    assert predict(frozenset(['abc']),g)[0]=={'abc':None}
    print('inventions passed',g())


if __name__=='__main__':tests()
