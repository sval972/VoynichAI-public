"""Pure calculation for invented offset indicators. Extend the V recurrence without replacing its checks."""
import sys,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import move_chain as v
FIELDS=('common','IT','ZL','neither','discordant','adjacent','links','leftoverIT','leftoverZL','residual',
        'forced','possible','forcedR','forcedL','possibleR','possibleL','ways','right_min','right_max',
        'left_min','left_max','net_min','net_max','ambiguous')
def segment(letter,n,bar,start):
    # Close a maximal alternating chain before adding a barrier if present.
    if not n:letter=''
    x=(n+int(letter=='A'))//2;y=n-x
    (_,h,_,_,ways,l,u),forced=v.runinfo(letter,n)
    allpos=range(n-1) if n%2 else forced
    def edge(j):
        k=start+j+1
        return (k,k+1) if (letter=='A')==(j%2==0) else (k+1,k)
    I={edge(i) for i in forced};U={edge(i) for i in allpos}
    fr=sum(a<b for a,b in I);pr=sum(a<b for a,b in U)
    values=(int(bar=='X'),x,y,int(bar=='.'),n,max(0,n-1),h,x-h,y-h,n-2*h,len(I),len(U),
            fr,len(I)-fr,pr,len(U)-pr,ways,l,u,h-u,h-l,2*l-h,2*u-h,h-len(I))
    return dict(zip(FIELDS,values,strict=True)),I,U
def combine(A,B):
    d={k:A[k]+B[k] for k in FIELDS}
    d['ways']=A['ways']*B['ways']
    return d
def bounds(a,b):
    if a is None or b is None:return None
    if len(a)!=len(b) or set(a+b)-set('01?'):raise ValueError
    zero,_,_=segment('',0,'',0)
    states={('',0):(zero,zero,set(),set())}
    for i in range(len(a)+1):
        opts=[''] if i==len(a) else [v.symbol(x,y) for x,y in itertools.product(v.options(a[i]),v.options(b[i]))]
        new={}
        for (first,n),(lo,hi,always,maybe) in states.items():
            for z in opts:
                if z in ('A','B') and n and (first==z)==(n%2==0):
                    key=first,n+1;L,H,I,U=lo,hi,always,maybe
                else:
                    piece,A,B=segment(first,n,z,i-n)
                    key=(z,1) if z in ('A','B') else ('',0)
                    L,H,I,U=combine(lo,piece),combine(hi,piece),always|A,maybe|B
                if key in new:
                    X,Y,J,V=new[key]
                    L={k:min(X[k],L[k]) for k in FIELDS}
                    H={k:max(Y[k],H[k]) for k in FIELDS}
                    I=I&J;U=U|V
                new[key]=L,H,I,U
        states=new
    lo,hi,I,U=states['',0]
    l,h,S,count=v.bounds(a,b)
    cols=('common','links','leftoverIT','leftoverZL','forced','ways','right_min','right_max','left_min','left_max','net_min','net_max')
    assert tuple(lo[k] for k in cols)==l and tuple(hi[k] for k in cols)==h
    assert count==2**(a+b).count('?') and {(min(x,y)-1,'A' if x<y else 'B') for x,y in I}==S
    assert len(I)<=lo['forced']<=hi['forced']<=hi['links']<=hi['possible']<=len(U)
    return lo,hi,I,U
def test():
    import cut_reference as ref
    assert bounds(None,'01') is None
    for alphabet,n in [('01',6),('01?',4)]:
        for length in range(n+1):
            for p in itertools.product(alphabet,repeat=2*length):
                a=''.join(p[:length]);b=''.join(p[length:])
                z=bounds(a,b)
                assert z==ref.envelope(a,b,ref.brute)
    for a,b in [('10'*40,'0?'*40),('1100'*30,'?001'*30),('00111'*30,'??001'*30),('001'*40,'?0?'*40)]:
        assert bounds(a,b)==ref.factor(a,b)
if __name__=='__main__':
    assert __debug__
    test();print('range tests passed')
