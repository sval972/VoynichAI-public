import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opens_mask import *
"""Invented openings. Four recorded comparisons by direct pairs and an
independent, pre-aggregated check for the balanced repeated design."""
from fractions import Fraction as Q
def avg(v):
    z=list(v);return Q(sum(z),len(z))

def book(mode,positive):
    # Long and short block on each sheet. Add ordinary nonmember outer tokens implicitly.
    U=[]
    for h in range(4):
        for j,(u,v) in enumerate([("aabb","bcc"),("ab","bcc")]):
            for r,shape in enumerate([u,v]):
                for i,x in enumerate(shape):
                    rank=i+1+(len(u) if r else 0)
                    flag=int(r==0 and i<len(u)-1)
                    if positive:
                        if mode=='heading':word=('p'+x if flag else 'k'+x) # separate lexical entries
                        if mode=='variant':word=('p' if flag else 'k')+x # alternate forms of x
                        if mode=='editor':word=('k'+x,'p'+x)[flag] # resolve ambiguity
                        if mode=='hands':word=['p','k'][int(not flag)]+x # two hidden contributors
                    else:
                        if mode=='heading':word='k'+x # same class everywhere
                        if mode=='variant':word=('k' if r else 'p')+'a'
                        if mode=='editor':word=('k' if r==0 and i==0 else 'p')+'a'
                        if mode=='hands':word=('p' if h%2 else 'k')+'a'
                    U.append((h,j,r,i,rank,word[1],int(word[0]=='p')))
    return U

def compare(U):
    R=defaultdict(list);B=defaultdict(lambda:defaultdict(list));I=defaultdict(list);G=defaultdict(list)
    for h,j,r,i,k,x,a in U:
        if r:continue
        for t,l,s,o,m,y,b in U:
            if h!=t and k==m and s:R[tuple(sorted((h,t)))].append(a-b)
            if (h,j)!=(t,l):continue
            if not s and i<o:I[h,j].append(a-b)
            if not s:continue
            if x==y:B[h,j][x].append(a-b)
            def odd(frame):
                c=Counter(row for sheet,_,row,_,_,f,_ in U if sheet!=h and f==frame)
                return Q(2*c[0]+1,2*c[1]+1)
            G[h,j].append(Q(1+(odd(x)>odd(y))-(odd(x)<odd(y)),2))
    def mean1(C):
        return avg(avg(avg(v) for (a,j),v in C.items() if a==h) for h in range(4))
    return [avg(avg(avg(v) for p,v in R.items() if h in p) for h in range(4)),
            mean1({a:[avg(v) for v in C.values()] for a,C in B.items()}),mean1(I),mean1(G)]

def uncertain(U):
    # A second opening of each length contains the complementary members.
    # A doubtful boundary on either side masks a site. Cumulative rank
    # still includes every member, even if none is eligible in a clone.
    full=[];kept=[]
    for h,j,r,i,k,x,a in U:
        for alt in (0,1):
            v=(h,j+2*alt,r,i,k,x,a^alt)
            full.append(v)
            divisions=['uncertain' if alt else 'certain']*(i+2)
            if divisions[i:i+2]==['certain']*2:kept.append(v)
    assert kept==U
    return full,kept

def check():
    # Positive example. Across-sheet rank matches only long 3,4 vs short 3,4.
    # Only b repeats across rows. Early-late means 3/6 and 1/1.
    # Remaining frames a > b > c since a is confined to the first row,
    # c to the second. b/b ties in two of twelve and one of six pairs.
    P=[Q(1,2),Q(1,4),Q(3,4),Q(11,12)]
    # Counterexamples. Uniform headings retain frame counts. Pure row change
    # removes within-row contrast. Resolving only first sites as k leaves ranks
    # 3,4 unchanged from row two and contrasts of -3/6 and -1.
    N=dict(heading=[0,0,0,Q(11,12)],variant=[1,1,0,Q(1,2)],
           editor=[0,-Q(3,8),-Q(3,4),Q(1,2)],hands=[0,0,0,Q(1,2)])
    out={}
    for mode,ref in N.items():
        assert book(mode,1)==book('heading',1)
        for p in (0,1):
            v=compare(book(mode,p))
            assert v==(P if p else ref),(mode,p,v)
            if mode=='editor':
                full,kept=uncertain(book(mode,p))
                assert compare(full)==[0,0,0,v[-1]] and compare(kept)==v
            out[mode+str(p)]=list(map(str,v))
    print(out)
if __name__=='__main__':safe();check()
