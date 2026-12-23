"""Report constants and invented strings only. No filesystem or source access."""
from functools import lru_cache
from itertools import combinations, product
from math import ceil


def floor(sizes, L, d=0):
    if max(sizes) >= L:
        return 0
    if max(sizes) == L-1:
        return d+1
    return d+1+sum(L-2-k for k in sizes)


def arithmetic():
    for name,D,lower,expected in [
        ('common literal',35,(66,66,55),(61,62,63)),
        ('common compound',35,(67,67,56),(64,65,66)),
        ('IT literal',37,(70,69,58),(73,71,74)),
        ('IT compound',37,(71,71,59),(76,77,77)),
        ('ZL literal',37,(70,70,58),(73,74,74)),
        ('ZL compound',37,(72,71,60),(79,77,80)),
        ('Hand 3 literal',0,(50,),(13,)),
        ('Hand 3 compound',0,(51,),(16,)),
        ('Caesar direct',0,(198,),(457,)),
        ('Vitruvius direct',0,(264,),(655,))]:
        got=tuple(floor((44,)*3,L,d) for L,d in zip(lower,(0,1,D)))
        assert got==expected
        # Independent count by explicitly dealing exceptions cyclically after padding.
        for bound,L,d in zip(got,lower,(0,1,D)):
            assert 45+ceil((bound-1-d)/3)<L<=45+ceil((bound-d)/3)
        print(name,got,'max',max(got),'edit',ceil(max(got)/2))
    for L,expected in [(198,(282,0)),(264,(480,275))]:
        got=tuple(floor((102,q*102,q*103),L) for q in (1,2))
        assert got==expected
        for q,e in enumerate(got,1):
            slots=[103,q*102+1,q*103+1]
            if e:
                for _ in range(e-1):
                    j=slots.index(min(slots))
                    slots[j]+=1
                assert slots==[L-1]*3
            else:
                assert max(slots)>L-1
        print('target',L,got)


def cuts(w):
    return tuple((w[:i],w[i:j],w[j:]) for i in range(len(w)+1)
                 for j in range(i,len(w)+1))


@lru_cache(None)
def width(words):
    # Minimize by every simultaneous cut choice. Trivial all-in-first upper.
    best=len(words)
    for paths in product(*(cuts(w) for w in words)):
        best=min(best,max(len(set(s)) for s in zip(*paths)))
    return best


def tiny():
    pool=('a','b','aa','ab','ba','bb')
    # Independent book enumeration allows unused slots, empties and extra outputs.
    menus=[x for i in (1,2) for x in combinations(('',)+pool,i)]
    covered={}
    for a,b,c in product(menus,repeat=3):
        k=tuple(map(len,(a,b,c)))
        mask=sum(1<<j for j,w in enumerate(pool)
                 if w in {x+y+z for x,y,z in product(a,b,c)})
        covered.setdefault(k,set()).add(mask)
    tested=0
    for mask in range(1,1<<len(pool)):
        words=tuple(w for i,w in enumerate(pool) if mask>>i&1)
        for d in range(len(words)):
            L=min(map(width,combinations(words,len(words)-d)))
            for k,images in covered.items():
                e=min((mask&~image).bit_count() for image in images)
                assert e>=floor(k,L,d)
                tested+=1
    # Single letters: all non-active roles must offer empty. Enumerate active roles.
    def single_capacity(k):
        return max(sum(k[i]-(len(active)>1) for i in active)
                   for n in range(1,4) for active in combinations(range(3),n))
    for k in product(range(1,5),repeat=3):
        for n in range(1,17):
            for d in range(n):
                L=next(j for j in range(1,18) if single_capacity((j,)*3)>=n-d)
                assert max(0,n-single_capacity(k))>=floor(k,L,d)
                tested+=1
    # Eight binary triples plus seven fresh singletons. Removing just the
    # triples gives width 4. The binary product itself misses only seven.
    assert single_capacity((3,)*3)==6 and single_capacity((4,)*3)==9
    assert 7<floor((2,)*3,4,8)
    assert width(('a','aa'))==2 and width(('a',))==1
    # A removed cut can spoil both original tokens, and inserting can spoil one.
    assert 'a'+'b'=='ab' and not {'a','b'}.intersection({'ab'})
    print('tiny inequalities',tested)


def transducers():
    # 2-state machines on 2 inputs. Independent whole-word traversal and
    # segment boundaries. Include partial, erasing and output-colliding maps.
    alphabet=('','0','1')
    roles=(('','01','1'),('','0'),('','10','1'))
    n=0
    for edges in product((None,0,1),repeat=4):
        for values in product(alphabet,repeat=4):
            for tails in (('',''),('x','yz')):
                stocks=[set(),set(),set()]
                for j,role in enumerate(roles):
                    for word,start in product(role,range(1 if j==0 else 2)):
                        state=start
                        chunk=''
                        for t in word:
                            key=2*state+int(t)
                            if edges[key] is None:
                                break
                            chunk+=values[key]
                            state=edges[key]
                        else:
                            stocks[j].add(chunk+(tails[state] if j==2 else ''))
                assert all(len(s)<=len(role)*(1 if j==0 else 2)
                           for j,(s,role) in enumerate(zip(stocks,roles)))
                possible={''.join(parts) for parts in product(*stocks)}
                for parts in product(*roles):
                    state=0
                    chunks=[]
                    for t in ''.join(parts):
                        idx=int(t)+2*state
                        state=edges[idx]
                        if state is None:
                            break
                        chunks.append(values[idx])
                    else:
                        assert ''.join(chunks)+tails[state] in possible
                n+=1
    # No reset: two distinct suffixes both toggle the state, output nothing.
    # Each first symbol has two one-symbol outputs, one per starting state.
    state=0
    images=set()
    for first,second in product(range(9),range(2)):
        images.add((state,first))
        state=1-state
    assert len(images)==18>9+4+2
    print('tiny transducers',n)


def digit_limit(m,q,tail):
    a=min(m,q)
    return m+10*min(q,3*a)+3*a*tail


def digits():
    # Reachability counted independently by enumerating complete 1..30 fields.
    # State maps: all binary transitions on 0,1,2,3 plus cyclic higher digits.
    n=0
    for q in (1,2,3,10):
        identity=tuple(j//4 for j in range(4*q))
        family=product(range(q),repeat=4*q) if q<=2 else [tuple(range(4*q)),identity]
        for delta in family:
            for m in (1,8,12):
                for tail in (False,True):
                    pieces=set()
                    for sign,num in product(range(m),range(1,31)):
                        pieces.add(('s',sign))
                        st=sign%q
                        for j,t in enumerate(str(num)):
                            v=int(t)
                            pieces.add(('d',st,v,tail and j==len(str(num))-1))
                            st=delta[st*4+v]%q if v<4 else (st+v)%q
                    assert len(pieces)<=digit_limit(m,q,tail)
                    # All signs can reach every state collectively, but the
                    # leading digit can collapse all states before terminal 0.
                    if m>=q and delta==identity:
                        assert len(pieces)==digit_limit(m,q,tail)
                    if m>=q==2 and not any(delta):
                        assert len(pieces)==digit_limit(m,q,tail)-1
                    n+=1
    print('reachable menus',n)
    for m,q in product((8,12),(1,2,3)):
        print(m,q,[digit_limit(m,q,t) for t in (False,True)])


if __name__=='__main__':
    assert __debug__
    arithmetic()
    tiny()
    transducers()
    digits()
