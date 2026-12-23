"""Independent ordered-edge audit. Pure in-memory functions on two indicator sequences."""
from itertools import product,combinations
import sys
from pathlib import Path
from math import prod
from functools import lru_cache
def positions(a,b):
    if len(a)!=len(b) or (set(a)|set(b))-set('01'):raise ValueError
    # Keep 1-based offset from left. Common cuts disappear without contracting positions.
    i={k for k,v in enumerate(a,1) if v=='1'}
    j={k for k,v in enumerate(b,1) if v=='1'}
    return i&j,i-j,j-i
def legal(x,y):
    return sorted((i,j) for i in x for j in y if abs(i-j)==1)
def paths(edges):
    # All optimal link SETS partitioned by final edge, avoiding skip-path duplicates.
    # (size, multiplicity, intersection, union, min right, max right)
    base=(0,1,set(),set(),0,0)
    def combine(H):
        h=max(v[0] for v in H);A=[v for v in H if v[0]==h]
        return (h,sum(v[1] for v in A),set.intersection(*(v[2] for v in A)),set.union(*(v[3] for v in A)),
            min(v[4] for v in A),max(v[5] for v in A))
    ends={}
    for i,j in sorted(edges):
        h,w,I,U,l,r=combine([base]+[p for (s,t),p in ends.items() if s<i and t<j])
        edge={(i,j)}
        ends[i,j]=(h+1,w,I|edge,U|edge,l+(i<j),r+(i<j))
    return combine([base]+list(ends.values()))
def brute(edges):
    for n in reversed(range(len(edges)+1)):
        P=[set(seq) for seq in combinations(sorted(edges),n)
           if all(i<k and j<l for (i,j),(k,l) in zip(seq,seq[1:]))]
        if P:
            right=[sum(i<j for i,j in S) for S in P]
            return n,len(P),set.intersection(*P),set.union(*P),min(right),max(right)
def actual(a,b,engine=paths):
    X,A,B=positions(a,b);E=legal(A,B)
    n,ways,forced,possible,l,r=engine(E)
    fs=sum(i<j for i,j in forced);ps=sum(i<j for i,j in possible)
    return dict(common=len(X),IT=len(A),ZL=len(B),neither=len(a)-len(X)-len(A)-len(B),
        discordant=len(A)+len(B),adjacent=len(E),links=n,leftoverIT=len(A)-n,leftoverZL=len(B)-n,
        residual=len(A)+len(B)-2*n,forced=len(forced),possible=len(possible),
        forcedR=fs,forcedL=len(forced)-fs,possibleR=ps,possibleL=len(possible)-ps,
        ways=ways,right_min=l,right_max=r,left_min=n-r,left_max=n-l,
        net_min=2*l-n,net_max=2*r-n,ambiguous=n-len(forced)),forced,possible
def resolutions(a,b):
    for z in product(*( ('0','1') if t=='?' else (t,) for t in a+b)):
        yield ''.join(z[:len(a)]),''.join(z[len(a):])
def envelope(a,b,engine=paths):
    L={};H={};I=None;U=set()
    for x,y in resolutions(a,b):
        d,i,u=actual(x,y,engine)
        if I is None:L=d.copy();H=d.copy();I=i.copy()
        else:
            for k,v in d.items():
                if v<L[k]:L[k]=v
                if v>H[k]:H[k]=v
            I&=i
        U|=u
    return L,H,I,U
def barrier(a,b):
    """Independent backward audit for arbitrarily many doubts in one edition.
    Split at first doubt resolved equal. Each preceding doubt must be exclusive.
    The first equality breaks every crossing edge. A suffix has independent choices.
    """
    assert '?' not in a or '?' not in b
    @lru_cache(None)
    def run(i):
        x=y='';choices=[]
        def fixed(x,y):
            d,I,U=actual(x,y)
            def shift(p):return {(l+i,r+i) for l,r in p}
            return d,d,shift(I),shift(U)
        for k in range(i,len(a)):
            if '?' in (a[k],b[k]):
                c=a[k] if b[k]=='?' else b[k]
                l,h,I,U=fixed(x+c,y+c)
                v,w,S,T=run(k+1)
                def merge(m,n):return {z:m[z]*n[z] if z=='ways' else m[z]+n[z] for z in m}
                choices.append((merge(l,v),merge(h,w),I|S,U|T))
                x+=str(1-int(c)) if a[k]=='?' else c
                y+=str(1-int(c)) if b[k]=='?' else c
            else:x+=a[k];y+=b[k]
        choices.append(fixed(x,y))
        return ({z:min(v[0][z] for v in choices) for z in choices[0][0]},
                {z:max(v[1][z] for v in choices) for z in choices[0][0]},
                set.intersection(*(v[2] for v in choices)),set.union(*(v[3] for v in choices)))
    return run(0)
def factor(a,b):
    if len(a)!=len(b) or (set(a)|set(b))-set('01?'):raise ValueError
    # Two positions belong to different components whenever no assignments can link them.
    def can(i,j):return a[i]!='0' and b[i]!='1' and b[j]!='0' and a[j]!='1'
    cuts=[0]+[i for i in range(1,len(a)) if not(can(i-1,i) or can(i,i-1))]+[len(a)]
    Z=[];I=set();U=set()
    for left,right in zip(cuts,cuts[1:]):
        x=a[left:right];y=b[left:right]
        l,h,S,T=barrier(x,y) if x.count('?')+y.count('?')>10 else envelope(x,y)
        Z.append((l,h))
        I.update((i+left,j+left) for i,j in S);U.update((i+left,j+left) for i,j in T)
    def merge(t):
        return {k:(prod if k=='ways' else sum)(v[t][k] for v in Z) for k in Z[0][0]}
    return merge(0),merge(1),I,U
def test():
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import move_chain as v
    # Independent cross-check against original V definitions.
    for n in range(8):
        for bits in product('01',repeat=2*n):
            a=''.join(bits[:n]);b=''.join(bits[n:])
            d,I,U=actual(a,b)
            assert (d,I,U)==actual(a,b,brute)
            z,T=v.binary(''.join(v.symbol(x,y) for x,y in zip(a,b)))
            assert z==(d['common'],d['links'],d['leftoverIT'],d['leftoverZL'],d['forced'],d['ways'],
                      d['right_min'],d['right_max'],d['left_min'],d['left_max'],d['net_min'],d['net_max'])
            assert T=={(min(i,j)-1,'A' if i<j else 'B') for i,j in I}
    for n in range(5):
        for bits in product('01?',repeat=2*n):
            a=''.join(bits[:n]);b=''.join(bits[n:])
            assert factor(a,b)==envelope(a,b,brute)
            if '?' not in a or '?' not in b:assert barrier(a,b)==factor(a,b)
    assert actual('110','011')[0]['links']==0
    assert actual('1010','0101')[0]['adjacent']==3
    assert actual('1010','0101')[0]['possible']==2
    assert actual('101','010')[0]['ways']==2
if __name__=='__main__':
    assert __debug__
    test();print('binary, ternary, barriers and direction checks passed')
