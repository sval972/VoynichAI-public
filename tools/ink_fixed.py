import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ink_stock import *
from ink_sign import Q,k,tail,bins,half,brute
from math import lcm
from functools import lru_cache

def rate(law,p,scheme):
    # given two usable exposures. Categories agree+, agree-, tie, discordant win, other discordant
    if law=='ideal':return p,1-p,Q(),Q(),Q()
    a=Q(9,10);v=[Q(),Q(),1-a,Q(),Q()]
    for h,mass in [(1,p),(-1,1-p)]:
        if law in ('book+','book-'):
            v[int(law=='book-')]+=mass*a;continue
        if law=='copy':
            v[0]+=mass*a/10;v[1]+=mass*a/10;mass*=Q(4,5)
        acc=(Q(19,20) if (h>0)==(law=='direct') else Q(3,5)) if law in ('direct','reverse') else a
        for i,j in itertools.product([-1,1],repeat=2):
            z=mass*a*(acc if i==h else 1-acc)*(acc if j==h else 1-acc)
            if i==j:v[int(i<0)]+=z;continue
            x,y={'equal':(i,j),'first':(2*i,j),'positive':(i+int(i>0),j+int(j>0)),
                 'negative':(i-int(i<0),j-int(j<0)),'unknown':(0,0)}[scheme]
            v[3+int(x+y<=0)]+=z
    assert sum(v)==1
    if law not in ('book+','book-'):
        b,t=brute(law,p)
        assert b==(v[0]+v[1])*a*a and t*(v[0]+v[1])==v[0]
    return tuple(v)

@lru_cache(None)
def compute(v):
    # Integer DP. State counts of agreeing positives, ties, discordances and discordant wins.
    D=lcm(*(x.denominator for x in v));coef=[int(D*x) for x in v]
    moves=[(1,0,0,0),(0,0,0,0),(0,1,0,0),(0,0,1,1),(0,0,1,0)]
    U={(0,0,0,0):1};ans=[]
    for m in range(21):
        totals=[0,0,0]
        for (w,t,d,j),b in U.items():
            totals[0]+=b
            if w+j>=k(m):totals[1]+=b
            if w>=k(m-d-t):totals[2]+=b
        ans.append([Q(z,D**m) for z in totals])
        u=Counter()
        for (w,t,d,j),b in U.items():
            for (x,y,h,l),n in zip(moves,coef):
                if n and d+h<=2:u[w+x,t+y,d+h,j+l]+=b*n
        U=u
        # Independent binomial composition by discordance then non-ties
        R=[Q()]*3;f=v[3]+v[4]
        for d,z in enumerate(bins(m,f)[:3]):
            if not z:continue
            R[0]+=z
            for j,b in enumerate(bins(d,v[3]/f if f else Q())):
                R[1]+=z*b*tail(m-d,max(0,k(m)-j),v[0]/(1-f))
            for nt,b in enumerate(bins(m-d,(v[0]+v[1])/(1-f))):
                R[2]+=z*b*tail(nt,k(nt),v[0]/(v[0]+v[1]))
        assert R==ans[-1]
        if m==5:
            A=[0,0,0]
            for r in itertools.product(range(5),repeat=m):
                if sum(i>2 for i in r)>2:continue
                b=1
                for i in r:b*=coef[i]
                A[0]+=b
                if sum(i in (0,3) for i in r)>=k(m):A[1]+=b
                if r.count(0)>=k(r.count(0)+r.count(1)):A[2]+=b
            assert A==totals
    return ans
def full(law,p,scheme):
    if law=='book':
        A,B,C=[compute(rate(h,p,scheme)) for h in ['symmetric','book+','book-']]
        T=[[(8*x+y+z)/10 for x,y,z in zip(*v)] for v in zip(A,B,C)]
    else:T=compute(rate(law,p,scheme))
    out={}
    for n in range(14,21):
        z=[sum(T[m][j]*a for m,a in enumerate(bins(n,Q(81,100))) if m>=14) for j in range(3)]
        out[n]=dict(eligible=T[n],assigned=z,given_pass=[v/z[0] for v in z[1:]])
    return out
def run():
    assert [k(n) for n in range(14,21)]==[11,12,12,13,13,14,15]
    out={}
    for t in [50,65,80,90]:
        p=Q(t,100)
        U={law:{z:full(law,p,z) for z in ['unknown','equal','first','positive','negative']}
           for law in ['symmetric','direct','reverse','copy','book']}
        for v in U.values():assert v['unknown']==v['negative']==v['equal']
        U['simple']={n:[k(n),tail(n,k(n),p),tail(n-2,k(n),p),
            tail(n-2,k(n-2),p) if n>=16 else 0] for n in range(14,21)}
        out[t]=U
    for m in range(14,21):print(m,*[round(float(out[t]['simple'][m][1]),5) for t in out])
    for t in (50,80):
        for law in ['symmetric','direct','reverse','copy','book']:
            u=out[t][law];v=u['equal'][16]
            print(t,law,*[round(float(x),4) for x in [*v['eligible'],*v['assigned'],u['positive'][16]['assigned'][1],u['first'][16]['assigned'][1],u['equal'][20]['assigned'][1]]])
    return json.loads(json.dumps(out,default=str))
if __name__=='__main__':
    safe();z=run()
    if sys.argv[1:]==['write']:save('fixed',z)
    else:assert sys.argv[1:]==['verify']
    assert get('fixed')==z
