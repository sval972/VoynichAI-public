"""Published target bounds only. Five previously enrolled OSTA field groups. No text output."""
from collections import Counter
from hashlib import sha256
from itertools import product
from math import gcd
from pathlib import Path
import re

PIN='dbb273f451f89a811ae2a09cf08d8bea4bace7ee3a5399b2901342660feae0d5'


def practice():
    base=Path(__file__).resolve().parents[1]/'literature/raw/MARGIN_COLUMN'
    assert sha256((base/'osta_license.md').read_bytes()).hexdigest()=='b1dc6cfbfc8a8fa18c77c66943087fa4cc007fae1b184c228fee81144c4b7257'
    raw=(base/'osta_lap.txt').read_bytes()
    assert sha256(raw).hexdigest()==PIN
    text=raw.decode()
    starts=list(re.finditer(r'\{RUB\.',text))
    def field(i):
        lead=text[starts[i].end():starts[i+1].start()].split('{IN',1)[1]
        s=' '.join(re.sub(r'-\s*\n\s*','',lead).split())
        return re.search(r'(?i)\bde(?:l|\[l\])(?:os)?\.?\s+(.{1,25}?)\s+grados?\b',s[:90])[1]
    roman=[]
    mixed=[]
    errors=[]
    for g,(start,n) in enumerate(zip((91,123,154,185,216),(14,26,28,26,24))):
        batch=[]
        for j in range(30):
            word=field(start+j)
            mixed.append(word)
            core=word.replace('<<o>>','')
            if not re.fullmatch('[.xvij]+',core):
                continue
            digits=[dict(i=1,v=5,x=10)[c] for c in core.replace('.','').replace('j','i')]+[0]
            value=sum(a if a>=b else -a for a,b in zip(digits,digits[1:]))
            if value!=j+1:
                errors.append((g,j+1,value))
            batch.append(word)
        assert len(batch)==n
        roman.extend(batch)
    assert errors==[(0,29,19),(1,25,15)] and (len(roman),len(mixed))==(118,150)
    return roman,mixed


def rank(rows):
    # Integer row elimination with primitive normalization.
    piv={}
    for row in rows:
        w=list(row)
        for j in range(len(w)):
            if not w[j]:
                continue
            if j not in piv:
                piv[j]=w
                break
            v=piv[j]
            w=[v[j]*x-w[j]*y for x,y in zip(w,v)]
            a=gcd(*w)
            if a>1:
                w=[x//a for x in w]
    # Independent lower check over a prime field, require equality here.
    p=1000003
    mat=list(map(list,zip(*rows)))
    k=0
    for j in range(len(rows)):
        h=next((i for i in range(k,len(mat)) if mat[i][j]%p),None)
        if h is None:
            continue
        mat[k],mat[h]=mat[h],mat[k]
        for i in range(k+1,len(mat)):
            mat[i]=[(mat[k][j]*x-mat[i][j]*y)%p for x,y in zip(mat[i],mat[k])]
        k+=1
    assert k==len(piv)
    return k


def affine(words):
    columns=sorted(set().union(*map(set,words)))
    first=Counter(min(words))
    return rank([[c[x]-first[x] for x in columns] for c in map(Counter,words)])


def ideal(style,j=False,marker=False):
    paths={}
    for t in ('add','sub'):
        if style not in (t,'either'):
            continue
        for n in range(1,31):
            tens='x'*(n//10)
            r=n%10
            d='v'*(r//5)+'i'*(r%5)
            if t=='sub':
                d={4:'iv',9:'ix'}.get(r,d)
            for rem in [d]+([d[:-1]+'j'] if j and d.endswith('i') else []):
                for tail in (['','!'] if marker else ['']):
                    paths[tens+rem+tail]=tuple(x for x in (tens,rem+tail) if x)
    return paths


def options(w):
    return [(w,)]+[(w[:i],w[i:]) for i in range(1,len(w))]


def cover(words):
    # Deterministic bounded build. Up to two fresh pieces from any one offered cut.
    # Credit all newly covered words. Compare the same pieces used in separate roles.
    W=sorted(set(words))
    acts={w:[frozenset(p) for p in options(w)] for w in W}
    menu=set()
    left=set(W)
    while left:
        scores={}
        for w in sorted(left):
            for a in acts[w]:
                extra=a-menu
                if extra in scores:
                    continue
                test=menu|extra
                hits=sum(any(b<=test for b in acts[x]) for x in left)
                scores[extra]=(-2*hits//len(extra),len(extra),tuple(sorted(extra)))
        menu.update(min(scores,key=scores.get))
        left={w for w in left if not any(b<=menu for b in acts[w])}
    for x in sorted(menu,reverse=True):
        if all(any(b<=menu-{x} for b in choices) for choices in acts.values()):
            menu.remove(x)
    return {w:next(p for p in options(w) if set(p)<=menu) for w in W}


def stats(paths):
    first={p[0] for p in paths.values() if len(p)==2}
    last={p[-1] for p in paths.values()}
    pool=first|last
    assert all(len(p) in (1,2) and all(p) and ''.join(p)==w for w,p in paths.items())
    # Independent enumeration using products, with and without role information.
    assert set(paths)<=last|{a+b for a in first for b in last}
    assert set(paths)<=pool|{a+b for a in pool for b in pool}
    return len(pool),len(first),len(last)


def machine_rank(words):
    # Full two-state transition counts. Within each start subtract its own reference.
    assert set(''.join(words))==set('ivx')
    hist=Counter()
    for table in product(range(2),repeat=6):
        rows=[]
        for start in (0,1):
            for i,w in enumerate(sorted(words)):
                s=start
                row=[0]*8
                for c in w:
                    j=3*s+'ivx'.index(c)
                    row[j]+=1
                    s=table[j]
                row[6+s]=1
                if i==0:
                    base=row
                v=[x-y for x,y in zip(row,base)]
                for end in (0,1):
                    assert v[6+end]==sum(v[k]*((table[k]==end)-(k//3==end)) for k in range(6))
                rows.append(v)
        r=rank(rows)
        assert r==rank([v[:6] for v in rows])<=6
        hist[r]+=1
    return sorted(hist.items())


def describe(name,paths,extra=False):
    w=sorted(paths)
    r=affine(w)
    b,f,l=stats(paths)
    print(name,len(w),r,b,f,l,[(max(0,40-m-b),max(0,17-m-r)) for m in (8,12)])
    if extra:
        print('q2',machine_rank(w))


def controls():
    # Count rank survives fixed arbitrary outputs with erasure and reversal.
    w=['x','xx','xxx']
    assert affine(w)==1
    for code in ('','q','qrs'):
        forms=[p+code*len(x) for p in ('aa','zz') for x in w]
        assert rank([[s.count(c) for c in 'azqrs'] for s in forms])<=3
        assert affine([s[::-1] for s in forms])==affine(forms)
    # A freely varying third field adds dimensions, despite a constant number.
    assert affine(['pa','pb','pc'])==2 and affine(['p'])==0
    # One panel and unary input but state-dependent output can exceed 1+1.
    assert rank([[z.count(a) for a in 'pab'] for z in ('pa','pab','paba')])==3
    assert stats({'kk':('k','k')})==(1,1,1)
    # Empty first/last pieces must be suppressed before classifying the final chunk.
    assert stats({'x':('x',),'xx':('x','x')})==(1,1,1)
    # A constant suffix after the last nonempty piece can require both variants.
    assert {'x','x!'}=={s for w in (('x!',),('x','x!')) for s in w}
    assert rank([[1,0],[0,1]])==2 # two permutations of same multiset cannot do this


if __name__=='__main__':
    if not __debug__:
        raise SystemExit(81)
    controls()
    for style in ('add','sub','either'):
        for j,tail in product(range(2),repeat=2):
            describe((style,j,tail),ideal(style,j,tail),not j and not tail)
    roman,mixed=practice()
    for label,words in [('Roman',roman),('Mixed',mixed)]:
        for mode in ('raw','atom','plain','fold'):
            fields=set(words)
            if mode=='atom':
                fields={s.replace('<<o>>','!') for s in words}
            elif mode in ('plain','fold'):
                fields={s.replace('<<o>>','').replace('.','') for s in words}
                if mode=='fold':
                    fields={s.replace('j','i') for s in fields}
            assert all(fields)
            paths=cover(fields)
            assert set(paths)==fields
            describe((label,mode),paths,label=='Roman' and mode=='fold')
        print(label,'dot/ordinal/j/space',*[sum(tag in s for s in words) for tag in ('.','<<o>>','j',' ')])
