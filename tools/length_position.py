"""Z. Sharp support-function bounds for a common curve, without reading decisions."""
from collections import Counter
from fractions import Fraction as F
import sys,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import length_mass as m
f=m.f
def dot(D,y):return sum(d*v for d,v in zip(D,y,strict=True))
def extremum(D,k):
    assert sum(D)==0
    if not k:return [int(v>0) for v in D]
    def increase(s):
        tail=0;orders=[]
        for i in range(len(D)-1,0,-1):
            tail+=D[i]*s
            if tail>0:orders.append((tail,i))
        idx={i for _,i in sorted(orders,reverse=True)[:k]}
        return [F(sum(j<=i for j in idx),k) for i in range(len(D))]
    return max((increase(1),[1-v for v in increase(-1)]),key=lambda x:dot(D,x))
def independent(D,k):
    if k==0:return sum(abs(x) for x in D)/2
    def dp(d):
        best=[d[0]*j for j in range(k+1)]
        for x in d[1:]:
            best=[x*j+max(best[max(0,j-1):j+1]) for j in range(k+1)]
        return max(best)/F(k)
    return max(dp(D),dp([-v for v in D]))
def solve(A,B,grid):
    covered=set(A)&set(B)
    mass=[sum(C[i] for i in covered) for C in (A,B)]
    assert all(mass) and sum(A.values())==sum(B.values())==1
    D=[A[i]-B[i] for i in grid]
    C=[A[i]/mass[0]-B[i]/mass[1] if i in covered else F(0) for i in grid]
    out=dict(grid=grid,mass=list(map(float,mass)),common=sorted(covered),values={})
    for name,k in [('free',0),('step',1),('smooth',50)]:
        y=extremum(D,k);u=dot(D,y);v=dot(C,extremum(C,k))
        assert u==independent(D,k) and v==independent(C,k)
        assert all(0<=x<=1 for x in y)
        if k:
            delta=[j-i for i,j in zip(y,y[1:])]
            assert min(delta)>=0 or max(delta)<=0
            assert max(map(abs,delta))<=F(1,k)
        comp=sum((A[i]-B[i])*x for i,x in zip(grid,y) if i in covered)
        out['values'][name]=dict(maximum=m.record(u),balanced_common=m.record(v),curve=[str(x) for x in y],
            within=float(comp),off=float(u-comp))
    return out
def apply(R,E,band):
    A=Counter();B=Counter()
    for (a,c),(b,d),w in m.weights(m.cells(R,E)):
        for key,r,j in ((A,a,c),(B,b,d)):
            n=R[r]['m'];key[10*j//n if band else min(j,n-j)]+=w
    return solve(A,B,list(range(10)) if band else list(range(4,max(max(A),max(B))+1)))
def check():
    for x in itertools.product((-1,0,1),repeat=4):
        d=[*x,-sum(x)]
        for k in [0,1,2,3,50]:
            val=dot(d,extremum(d,k))
            assert val==independent(d,k)
            if k==0:
                assert val==max(dot(d,z) for z in itertools.product([0,1],repeat=5))
            else:
                assert val==max(abs(dot(d,list(itertools.accumulate(bits,initial=0))))/F(k)
                    for bits in itertools.product([0,1],repeat=4) if sum(bits)<=k)
def run():
    f.safe();check()
    assert f.read('pins')==f.bind()
    q=f.read('frame');out={}
    for w in f.W:
        R=q[w]['rows'];E,_=f.offers(R)
        for label in ('all','out20'):
            V=[e for e in E if label=='all' or not any(R[i]['h'].startswith('q20-') for i,j in e)]
            for flag in (False,True):
                k=w+label+('band' if flag else 'end')
                t=apply(R,V,flag);out[k]=t
                print(k,t['mass'],[[round(v['maximum'][1],6),round(v['balanced_common'][1],6),round(v['off'],6)] for v in t['values'].values()])
    if sys.argv[1:]==['write']:f.put('position',out)
    else:assert sys.argv[1:]==['check'] and f.read('position')==out
if __name__=='__main__':run()
