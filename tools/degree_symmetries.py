"""Pure invented controls. No data access. Values are one-based."""
from collections import Counter, defaultdict
from itertools import permutations, combinations, product
from time import process_time

V=tuple(range(1,31))
D=tuple(range(10))


def ideal(style):
    def word(n):
        if style in ('bare','padded'):
            return tuple(map(int,str(n).zfill(1 if style=='bare' else 2)))
        u=n%10
        r='V'*(u//5)+'I'*(u%5)
        if style=='sub':
            r={4:'IV',9:'IX'}.get(u,r)
        return tuple('X'*(n//10)+r)
    return {n:word(n) for n in V}


def aligned(offset,direction):
    return tuple(1+(offset+direction*i)%30 for i in range(30))


def full(style):
    book=ideal(style)
    inv={v:k for k,v in book.items()}
    assert len(inv)==30
    alphabet=sorted(set().union(*map(set,inv)))
    def sig(words):
        return {c:Counter((len(w),j) for w in words for j,x in enumerate(w) if x==c)
                for c in alphabet}
    out={}
    for rev in (False,True):
        w=[s[::-1] if rev else s for s in book.values()]
        src,dst=sig(w),sig(inv)
        maps=[]
        def visit(key):
            if len(key)==len(alphabet):
                z=[tuple(key[c] for c in x) for x in w]
                if set(z)==set(inv):
                    maps.append(tuple(inv[x] for x in z))
                return
            c=alphabet[len(key)]
            for d in alphabet:
                if d not in key.values() and src[c]==dst[d]:
                    visit({**key,c:d})
        visit({})
        # Independent necessary filter from length-one members and degree counts.
        if len(alphabet)==3:
            direct=[]
            for p in permutations(alphabet):
                k=dict(zip(alphabet,p))
                transformed=[tuple(k[x] for x in z) for z in w]
                if set(transformed)==set(inv):
                    direct.append(tuple(inv[x] for x in transformed))
            assert sorted(direct)==sorted(maps)
        else:
            left=Counter(x[0] for x in w if len(x)==2)
            right=Counter(x[0] for x in inv if len(x)==2)
            if rev:
                assert sorted(left.values())!=sorted(right.values()) and not maps
            else:
                expected=set()
                for p,q in product(permutations((1,2)),permutations(range(4,10))):
                    key=(0,*p,3,*q)
                    expected.add(tuple(inv[tuple(key[c] for c in s)] for s in w))
                assert len(expected)==1440 and expected==set(maps)
        out[rev]=maps
    assert not out[True]
    group=out[False]
    orbits=tuple(sorted({tuple(sorted({p[i] for p in group})) for i in range(30)}))
    # Exhaust entire pointwise-base search by distinct masks and level.
    fixed=[sum((x==n)<<j for j,x in enumerate(col)) for n,col in enumerate(zip(*group),1)]
    frontier={(1<<len(group))-1:()}
    while True:
        winners=[a for bits,a in frontier.items() if bits.bit_count()==1]
        if winners:
            anchors=min(winners)
            break
        frontier={bits&mask:a+(v,) for bits,a in frontier.items()
                  for v,mask in enumerate(fixed,1) if bits&mask!=bits}
        assert frontier
    if style in ('bare','padded'):
        anchors=(14,5,6,7,8)
        assert sum(all(p[v-1]==v for v in anchors) for p in group)==1
        assert len(winners[0])==len(anchors)==5
    else:
        assert not anchors and group==[V]
    dihedral={aligned(t,d) for t,d in product(V,(1,-1))}
    assert len(dihedral)==60 and set(group)&dihedral=={V}
    print(style,'autos',len(group),'reversed',len(out[True]),'anchors',anchors,'cycle',len(set(group)&dihedral))
    if style=='bare':
        print('orbits',orbits)
    return {i:frozenset(o) for o in orbits for i in o}


def unordered(orbit,rev):
    # Actual labels outside {0,1,2,3} act interchangeably on both sides.
    # Enumerate all partial matchings of the four special digits, then complete.
    best=-1
    cases=mass=0
    book=ideal('bare')
    index={s:i for i,s in book.items()}
    from math import factorial
    for r in range(5):
        for left,right in product(combinations(range(4),r),permutations(range(4),r)):
            key=dict(zip(left,right))
            for a,b in zip(sorted(set(range(4))-set(left)),range(4,10)):
                key[a]=b
            for a,b in zip(range(4,10),sorted(set(range(4))-set(right))):
                key[a]=b
            for a,b in zip(sorted(set(D)-key.keys()),sorted(set(D)-set(key.values())),strict=True):
                key[a]=b
            assert len(set(key.values()))==10
            cases+=1
            mass+=factorial(6)**2//factorial(2+r)
            pair={}
            for i,w in book.items():
                y=tuple(key[c] for c in w)
                if rev:
                    y=y[::-1]
                if y in index:
                    pair[i]=index[y]
            if any(j not in orbit[i] for i,j in pair.items()) and len(pair)>best:
                best=len(pair)
                witness=tuple(key[i] for i in D),pair
    assert mass==factorial(10) and best==(14 if rev else 29)
    print('unordered',rev,cases,mass,best,witness)


def constraints(src,dst):
    if len(src)!=len(dst):
        return None
    pairs=frozenset(zip(src,dst))
    if len(dict(pairs))!=len(pairs) or len({b for a,b in pairs})!=len(pairs):
        return None
    return pairs


def clash(p,q):
    return any((a==c)!=(b==d) for a,b in p for c,d in q)


def clique(require,bad):
    # Maximum mutually consistent slots, branching on a conflicting pair.
    nbr={i:{j for j in require if clash(require[i],require[j])} for i in require}
    best=set()
    seen=set()
    def search(s):
        nonlocal best
        if not (s&bad) or len(s)<=len(best) or s in seen:
            return
        seen.add(s)
        i=max(s,key=lambda k:(len(s&nbr[k]),-k))
        if not (nbr[i]&s):
            best=s
        else:
            search(s-{i})
            search(s-nbr[i])
    search(frozenset(require))
    return best


def independent(req,bad):
    # Independent branch on an input digit. All its surviving occurrences
    # must share one image, or none survives. Reserve that image elsewhere.
    answer=0
    def solve(rows):
        nonlocal answer
        if len(rows)<=answer or not bad.intersection(rows):
            return
        cnt=Counter(a for p in rows.values() for a in p)
        if not cnt:
            answer=len(rows)
            return
        a=cnt.most_common(1)[0][0]
        opts=Counter(p[a] for p in rows.values() if a in p)
        for b in [x for x,f in opts.most_common()]+[None]:
            rest={}
            for i,p in rows.items():
                if (a in p and p[a]!=b) or (a not in p and b in p.values()):
                    continue
                rest[i]={x:y for x,y in p.items() if x!=a}
            solve(rest)
    solve(req)
    return answer


def cycle(orbit,rev):
    book=ideal('bare')
    outcomes=[]
    for t,d in product(range(30),(1,-1)):
        perm=aligned(t,d)
        bad={i for i in V if perm[i-1] not in orbit[i]}
        req={}
        other={}
        for i in V:
            src=book[i][::-1] if rev else book[i]
            dst=book[perm[i-1]]
            c=constraints(src,dst)
            if c is not None:
                req[i]=c
            p=dict(zip(src,dst))
            if tuple(p.get(x) for x in src)==dst and len(set(p.values()))==len(p):
                other[i]=p
        assert set(req)==set(other)
        solution=clique(req,bad)
        assert len(solution)==independent(other,bad)
        if not solution:
            continue
        key=dict(x for i in solution for x in req[i])
        assert len(set(key.values()))==len(key)
        key.update(zip(sorted(set(D)-key.keys()),sorted(set(D)-set(key.values())),strict=True))
        for i in solution:
            assert tuple(key[c] for c in (book[i][::-1] if rev else book[i]))==book[perm[i-1]]
        outcomes.append((len(solution),t,d,tuple(key[i] for i in D),tuple(sorted(solution))))
    for direction in (1,-1):
        items=[x for x in outcomes if x[2]==direction]
        print('cyclic',rev,direction,max(items,default=()),'ties',sum(x[0]==max(y[0] for y in items) for x in items))


if __name__=='__main__':
    assert __debug__
    for style in ('padded','add','sub','bare'):
        orbit=full(style)
    for rev in (False,True):
        unordered(orbit,rev)
        cycle(orbit,rev)
    print('cpu',process_time())
