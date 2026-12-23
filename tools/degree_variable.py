"""Pure invented inventories. No corpus access. Run under python -I -B."""
import sys
from collections import Counter,defaultdict
from itertools import combinations,permutations,product
from math import gcd
from pathlib import Path
from time import process_time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from free_hull_invented import certificate,collision
from free_hull_verify import verify,uniquely_decodable
from degree_symmetries import ideal

ABC='IVX'
def roman(sub):
    units=['','I','II','III','IV' if sub else 'IIII','V','VI','VII','VIII','IX' if sub else 'VIIII']
    return ['X'*(i//10)+units[i%10] for i in range(1,31)]

def render(words,key,r=1):
    return tuple(''.join(key[ABC.index(x)] for x in w[::r]) for w in words)

def roman_search(words,S):
    # Equivalent orientation convention: allow reversed source, with reversed emissions absorbed.
    assert len(S)==len(words) and len(S)<=30 and set(ABC)<=SYN(words)
    for r in [1,-1]:
        for key in permutations(sorted(S),3):
            out=render(words,key,r)
            if set(out)==S:
                yield r,key

def SYN(words):
    return {w for w in words if len(w)==1}

def decimal(k,r):
    z,*D=k
    a,b,c=D[:3]
    return tuple(D) + tuple(''.join((x,y)[::r]) for x in (a,b) for y in k)+(''.join((c,z)[::r]),)

def dec_search(S,n=9):
    assert len(S)==3*n+3 and 3<=n<=9
    for r in [1,-1]:
        W={w[::r] for w in S}
        for a,b in combinations(sorted(W),2):
            if not all(x+y in W for x in (a,b) for y in (a,b)):
                continue
            for t in W:
                if not t.startswith(a) or len(t)==len(a):
                    continue
                z=t[len(a):]
                if b+z not in W:continue
                for c in W:
                    if c in (a,b) or c+z not in W:continue
                    Y=W-{a+z,b+z,c+z}
                    P=set()
                    while Y:
                        x=min(Y,key=lambda t:(len(t),t))
                        if not {a+x,b+x}<=Y:break
                        Y-={x,a+x,b+x}
                        P.add(x)
                    if Y or not {a,b,c}<=P or z in P:continue
                    key=tuple(q[::r] for q in [z,a,b,c,*sorted(P-{a,b,c})])
                    assert set(decimal(key,r))==S
                    yield r,key

def ud(book):
    truth=uniquely_decodable(book)
    assert truth==(collision(set(book)) is None)
    return truth

def verify_inventory_solvers():
    for sub in [False,True]:
        assert roman(sub)==[''.join(w) for w in ideal('sub' if sub else 'add').values()]
    # All binary length-one/two triples. Direct toy brute force grouped by set.
    pool=['0','1','00','01','10','11']
    small=['I','V','X','VI','II','IX']
    for words in [small,None]:
        ref=defaultdict(set)
        for r in [1,-1]:
            for k in permutations(pool,3 if words else 4):
                if words:
                    out=render(words,k,r)
                else:
                    if k[1][::r]>=k[2][::r]:continue
                    out=decimal(k,r)
                if len(set(out))==len(out):ref[frozenset(out)].add((r,k))
        for S,want in ref.items():
            got=set(roman_search(words,S) if words else dec_search(S,3))
            assert {(r,k) for r,k in got if set(k)<=set(pool)}==want
        print('toy sets',len(ref))
    K=('bz','ab','abb','a','abbb','d','e','f','g','h')
    L=('z','ab','abb','abbb','a','d','e','f','g','h')
    for k in K,L:
        assert ud(k)
    x,y=decimal(K,1),decimal(L,1)
    assert set(x)==set(y) and len(set(x))==30 and x[2]==y[3] and x[29]==y[9]
    assert set(dec_search(set(x)))=={(1,K),(1,L)}
    # Adding digit z itself also spoils distinctness.
    k=K[:-1]+('z',)
    l=L[:-1]+('z',)
    assert set(decimal(k,1))==set(decimal(l,1)) and len(set(l))<10
    # Distinct extra digits can also break UD without spoiling the 30-element inventory.
    k=K[:-1]+('zz',)
    l=L[:-1]+('zz',)
    assert ud(k) and not ud(l) and set(decimal(k,1))==set(decimal(l,1)) and len(set(decimal(l,1)))==30
    for sub in [False,True]:
        s=roman(sub)
        key=('a','ab','ac')
        assert ud(key) and list(roman_search(s,set(render(s,key))))==[(1,key)]
    s=roman(False)
    a=('a','a'*5,'a'*10)
    b=('aa','a','a'*10)
    assert not ud(a) and not ud(b)
    assert set(render(s,a))==set(render(s,b)) and len(set(render(s,a)))==30
    sols=set(roman_search(s,set(render(s,a))))
    assert {(r,k) for r in [1,-1] for k in (a,b)}<=sols
    print('additive unary ordered pairs (direction,book)',len(sols))
    assert not ud(('a','b','abb'))
    assert len(set(render(roman(True),('a','b','abb'))))==30

def vector(w):
    return tuple(w.count(x) for x in ABC)

def cross(u,v):
    return tuple(u[i-2]*v[i-1]-u[i-1]*v[i-2] for i in range(3))

def diff(u,v):
    return tuple(a-b for a,b in zip(u,v))

def normal(v):
    return tuple(x//gcd(*v) for x in v)

def rigid():
    s=roman(True)
    # Two indecomposables. Compare all short compressed books, or their short sublanguages.
    seen={}
    for length in range(2,6):
        for tail in product('ab',repeat=length):
            for k in permutations(('a','b',''.join(tail))):
                for d in (1,-1):
                    w=render(s,k,d)
                    if len(set(w))<30:continue
                    f=frozenset(w)
                    assert f not in seen
                    seen[f]=w
    print('short compressed sets',len(seen))
    for c in ABC:
        restricted=[w for w in s if c not in w]
        assert max(map(len,restricted))<=5
        assert len({frozenset(render(restricted,p,d)) for p in permutations(ABC)
                    if p[ABC.index(c)]==c for d in (1,-1)})==4
    # Three indecomposables. Partition lengths by all equality planes.
    assert vector(''.join(s))==(42,15,36)
    cases=ties=0
    for p,d in product(permutations(ABC),[1,-1]):
        if d==1 and any(x==y for x,y in zip(p,ABC)):continue # identity or transposition
        z=render(s,p,d)
        forms={vector(w) for w in [*s,*z]}
        planes={normal(diff(x,y)) for x,y in permutations(forms,2)
                if min(diff(x,y))<0<max(diff(x,y))}
        rays={normal(cross(x,y)) for x,y in combinations(planes,2) if min(cross(x,y))>0}
        for kind,v in [(0,())]+[(1,x) for x in planes]+[(2,x) for x in rays]:
            def bucket(w):
                a=vector(w)
                if kind==0:return a
                if kind==1:return cross(v,a)
                return sum(x*y for x,y in zip(v,a))
            cases+=1
            if Counter(map(bucket,s))!=Counter(map(bucket,z)):continue
            ties+=1
            g=defaultdict(lambda:[0,0,0])
            for words,sign in ((s,1),(z,-1)):
                for w in words:g[bucket(w)][ABC.index(w[0])]+=sign
            assert any(any(cross(a,b)) for a,b in combinations(g.values(),2))
    print('length strata (including duplicates), equal profiles',cases,ties)

def isos(A,B):
    # Dictionaries path -> value. Necessary positional signatures, exact final equality.
    def signatures(P):
        counts=defaultdict(Counter)
        for w in P:
            for j,x in enumerate(w):counts[x][len(w),j]+=1
        return {x:tuple(sorted(cnt.items())) for x,cnt in counts.items()}
    sa,sb=signatures(A),signatures(B)
    if Counter(sa.values())!=Counter(sb.values()):return
    opts={x:{y for y in sb if sa[x]==sb[y]} for x in sa}
    xs=sorted(sa,key=lambda x:len(opts[x]))
    def visit(m):
        if len(m)==len(xs):
            T={tuple(m[x] for x in w):i for w,i in A.items()}
            if T.keys()==B.keys():yield {i:B[w] for w,i in T.items()}
            return
        x=xs[len(m)]
        for y in opts[x]-set(m.values()):yield from visit({**m,x:y})
    yield from visit({})

def refute(s,d,match):
    from fractions import Fraction
    def vec(x,y):return (*vector(x),*(-j for j in vector(y)))
    piv={}
    def reduce(row):
        a=list(row)
        for i,b in piv.items():
            m=a[i]
            if m:a=[x-y*m for x,y in zip(a,b)]
        return a
    pairs=[(s[i][::d],s[j]) for i,j in match.items()]
    for x,y in pairs:
        a=reduce(vec(x,y))
        if any(a):
            i=next(i for i,m in enumerate(a) if m)
            piv[i]=[Fraction(m,a[i]) for m in a]
    if any(not any(reduce(v)) for c in ABC for v in (vec(c,''),vec('',c))):return True
    forward={}
    back={}
    for x,y in pairs:
        for r in (1,-1):
            i=j=0
            a,b=x[::r],y[::r]
            for h in range(1,len(a)+1):
                for k in range(j+1,len(b)+1):
                    if not any(reduce(vec(a[:h],b[:k]))):
                        u,v=a[i:h][::r],b[j:k][::r]
                        if forward.setdefault(u,v)!=v or back.setdefault(v,u)!=u:return True
                        i,j=h,k
                        break
    if all(forward.get(x)==x for x in ABC):return any(x!=y for x,y in pairs)
    return False

def missing(sub):
    s=roman(sub)
    perm=[]
    for p,d in product(permutations(ABC),[1,-1]):
        z=render(s,p,d)
        if any(w in s and s.index(w)!=i for i,w in enumerate(z)):
            perm.append((len(set(z)&set(s)),p,d))
    print('permutation maximum overlap',max(perm))
    assert max(perm)[0]==(20 if sub else 19)
    planted=('I','VI','X')
    assert ud(planted)
    alt=render(s,planted)
    overlap=set(alt)&set(s)
    assert alt[4]==s[5] and len(overlap)==(24 if sub else 27)
    missing=29-len(overlap)
    ix={w:1<<i for i,w in enumerate(s)}
    direct=[]
    for c in ABC:
        u=[ix[w]|ix[w+c] for w in s if w+c in ix]
        v=[ix[w]|ix[c+w] for w in s if c+w in ix]
        direct.append([ix[c]]+[a|b for a in u for b in v])
    unusual=[]
    checked=slow=0
    for drop in combinations(range(30),missing):
        checked+=1
        mask=sum(1<<i for i in drop)
        if all(any(p&mask==0 for p in options) for options in direct):continue
        slow+=1
        keep={w:i for i,w in enumerate(s) if i not in drop}
        h=certificate(list(keep))
        verify(list(keep),h)
        if set(h['basis'])!=set(ABC):
            assert len(h['basis'])>3
            unusual.append(dict(zip(h['paths'],keep.values(),strict=True)))
    total=0
    conflicts=0
    for a,b in product(unusual,repeat=2):
        for d in (1,-1):
            for match in isos({w[::d]:i for w,i in a.items()},b):
                total+=1
                if any(i!=j for i,j in match.items()):
                    conflicts+=1
                    assert refute(s,d,match)
    print('ruled out',conflicts)
    print('subtractive?',sub,'masks, slower checks, coarser, possible maps',checked,slow,len(unusual),total)

if __name__=='__main__':
    assert __debug__
    start=process_time()
    verify_inventory_solvers()
    rigid()
    missing(False)
    missing(True)
    print('seconds',round(process_time()-start,3))
    assert process_time()-start<30
