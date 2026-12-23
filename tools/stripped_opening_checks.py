"""Self-contained rational controls. All words are invented tuples of flags."""
from collections import Counter
from fractions import Fraction as F
from itertools import product


Q,O,E,Z = range(4)  # mark, special base initial, trigger ending, ordinary
bits = (0,1)
cells = tuple(product(bits,repeat=2))


def strip(w):
    return w[1:] if w[0]==Q else w


def flags(w):
    return int(w[0]==Q),int(strip(w)[:1]==(O,))


def raw(cells0):
    # Nonconstant final-sign rate allows a later selection to change the mix.
    r = {}
    for (q,o),mass in cells0.items():
        p = F(3 if q^o else 1,4)
        start = (Q,)*q + (O if o else Z,)
        r[start+(E,)] = mass*p
        r[start+(Z,)] = mass*(1-p)
    share=r[(Q,Z,Z)]/3
    for w in ((Q,), (Q,Q)):
        r[w]=share
        r[(Q,Z,Z)]-=r[w]
    assert min(r.values())>0 and sum(r.values())==1
    return r


def models(r, a, t):
    b = {w:F(1,4) for w in r if not flags(w)[0]}
    m = sum(p for w,p in r.items() if flags(w)[0])
    whole,add = {},{}
    for y in bits:
        whole[y]={}
        add[y]=Counter({w:p/2 for w,p in r.items()})
        for w,p in r.items():
            whole[y][w]=p*(a[y]/m if flags(w)[0] else (1-a[y])/(1-m))
        for s,p in b.items():
            rate=t[y,flags(s)[1]]
            add[y][s]+=p*(1-rate)/2
            add[y][(Q,)+s]+=p*rate/2
        for d in (whole,add):
            assert set(d[y])==set(r) and min(d[y].values())>0 and sum(d[y].values())==1
        for w in ((Q,), (Q,Q)):
            assert add[y][w]==r[w]/2
    return whole,add


def table(row):
    h = Counter()
    for w,p in row.items():
        h[flags(w)]+=p
    return h


def mark(t):
    return sum(t[1,o] for o in bits)


def opening(t):
    return sum(t[q,1] for q in bits)


def identities(t):
    # A zero common column cannot disprove conditional invariance.
    return (all(t[0][q,0]*t[1][q,1]==t[0][q,1]*t[1][q,0] for q in bits),
            opening(t[0])==opening(t[1]))


def overlap():
    # Independently enumerate arbitrary half-fallback decompositions in eighths.
    # A common lower submass of 4/8 must fit both rows.
    rows=[dict(zip(cells,v)) for v in product(range(9),repeat=4) if sum(v)==8]
    lower=[dict(zip(cells,v)) for v in product(range(5),repeat=4) if sum(v)==4]
    checked=0
    for s,u in product(rows,repeat=2):
        lexical,same=identities([s,u])
        feasible=same and any(all(r[k]<=min(s[k],u[k]) for k in cells) for r in lower)
        assert feasible==(same and sum(abs(s[k]-u[k]) for k in cells)<=8)
        if lexical and mark(s)!=mark(u):
            pooled=Counter(s)+Counter(u)
            assert same==(pooled[0,0]*pooled[1,1]==pooled[0,1]*pooled[1,0])
            assert feasible==(same and abs(mark(s)-mark(u))<=4)
        checked+=1
    return checked


def chain(law,start,seq):
    p=F(1)
    for w in seq:
        p*=law[start][w]
        start=int(w[-1]==E)
    return p


def check_law(law,expected):
    t=[table(law[y]) for y in bits]
    assert identities(t)==expected
    # Fixed later observations reweight by current ending only. Test every
    # possible successor and enumerate all remaining suffixes explicitly.
    words=tuple(law[0])
    for y in bits:
        current=Counter()
        for seq in product(words,repeat=3):
            current[seq[0]]+=chain(law,y,seq)
        assert current==law[y]
    changed=False
    for successor in words:
        selected=[]
        for y in bits:
            masses={w:chain(law,y,(w,successor)) for w in words}
            selected.append(table({w:p/sum(masses.values()) for w,p in masses.items()}))
        assert all(not b or a for a,b in zip(identities(selected),expected))
        changed |= any(selected[y]!=t[y] for y in bits)
    assert changed

    # Adjacent switch, previous trigger on the second slot created by the
    # same base ending. Also include the downstream factor on the third slot.
    ratios=[]
    for s in words:
        if s[0]==Q:
            continue
        u=(Q,)+s
        lo=int(s[-1]==E)
        hi=1-lo
        odds=[law[y][u]/law[y][s] for y in bits]
        for v in words:
            before,after=((s,u,v),(u,s,v)) if hi else ((u,s,v),(s,u,v))
            assert chain(law,hi,after)/chain(law,hi,before)==odds[1]/odds[0]
        ratios.append(odds[1]/odds[0])
    return set(ratios)


def adversaries():
    # Conditional agreement can leave both states represented in all cells.
    uniform={k:F(1,4) for k in cells}
    selected=[{(q,o):F(3 if y==o else 1,8) for q,o in cells} for y in bits]
    assert identities([uniform]*2)==(True,True)
    assert identities(selected)==(False,False)
    # Line topic is a common cause of previous ending, mark and opening.
    # Within topic the two readings of the restriction both hold.
    def topic(p):
        return {(q,o):(p if q else 1-p)*(p if o else 1-p) for q,o in cells}
    a,b=map(topic,(F(1,4),F(3,4)))
    assert identities([a,a])==identities([b,b])==(True,True)
    t=[{k:(1-p)*a[k]+p*b[k] for k in cells} for p in (F(1,4),F(3,4))]
    assert identities(t)==(False,False) and list(map(opening,t))==[F(3,8),F(5,8)]
    # Same topic mixture, but O tracks Q, or Q tracks O and topic.
    # Neither mechanism uses the actual preceding ending in generation.
    def mimic(prob):
        rows=[]
        for y in bits:
            h=Counter()
            for z,q,o in product(bits,repeat=3):
                h[q,o]+=F(3 if z==y else 1,4)*prob(z,q,o)
            assert sum(h.values())==1
            rows.append(h)
        return rows
    lex=mimic(lambda z,q,o:F(3 if z==q else 1,4)*F(3 if q==o else 1,4))
    mix=mimic(lambda z,q,o:F(1,2)*(F(3 if z==q else 1,4) if o else F(1,2)))
    assert identities(lex)==(True,False) and identities(mix)==(False,True)
    assert all(mark(m[1])>mark(m[0]) for m in (lex,mix))
    # Same q rate by Y in two strata, reversed opening distributions by Q.
    def lexical(p,inv):
        return {(q,o):(p if q else 1-p)*F(3 if (q==o)^inv else 1,4) for q,o in cells}
    panels=[[lexical(p,j) for p in (F(1,4),F(3,4))] for j in bits]
    assert all(identities(panel)==(True,False) for panel in panels)
    assert identities([{k:sum(panel[y][k] for panel in panels)/2 for k in cells}
                       for y in bits])==(True,True)
    # Two eight-cell completions with all two-way margins unchanged.
    v={(y,q,o):(6 if y==q else 2) for y,q,o in product(bits,repeat=3)}
    u={k:n+(-1)**sum(k) for k,n in v.items()}
    for axis in range(3):
        def project(counts):
            out=Counter()
            for k,n in counts.items():
                out[k[:axis]+k[axis+1:]]+=n
            return out
        assert project(v)==project(u)
    def tag(c):
        return identities([{k:F(c[(y,)+k],16) for k in cells} for y in bits])
    assert tag(v)==(True,True) and tag(u)==(False,True)
    # Same YQ tables by exact base, change only which stratum starts with O.
    # Each tuple gives counts in YQ order 00,01,10,11.
    h=[(6,2,1,3),(3,1,4,4)]
    def label(inside):
        return [{(q,o):sum(col[2*y+q] for j,col in enumerate(h) if (j==inside)==o)
                 for q,o in cells} for y in bits]
    assert list(map(opening,label(0)))==[8,4] and list(map(opening,label(1)))==[4,8]
    assert identities(label(0))==identities(label(1))==(False,False)
    for k in cells:
        assert sum(row[k] for row in label(0))==sum(row[k] for row in label(1))


def main():
    r=raw({(q,o):F(3 if q==o else 1,8) for q,o in cells})
    a=(F(1,4),F(3,4))
    t={(y,o):F(4 if y else 1,5) for y,o in cells}
    whole,add=models(r,a,t)
    assert check_law(whole,(True,False))=={F(9)}
    odds=check_law(add,(False,True))
    assert max(odds)>2
    assert list(map(opening,map(table,whole.values())))==[F(3,8),F(5,8)]
    # Common RAW, none of the three flags separate these laws.
    same=models(raw({k:F(1,4) for k in cells}), (F(3,8),F(5,8)),
                {(y,o):a[y] for y,o in cells})
    assert all(table(same[0][y])==table(same[1][y]) and
               same[0][y]!=same[1][y] for y in bits)
    assert identities(list(map(table,same[0].values())))==(True,True)
    # Even the prescribed backoff permits steep odds with finite counts.
    assert ((F(3,4)+F(21,44))/(F(3,4)+F(1,44)))**2>2
    adversaries()
    print("grid row pairs",overlap(),"sequence laws",2,"productive swaps",sorted(odds))


if __name__=="__main__":
    assert __debug__
    main()
