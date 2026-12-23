"""Space-free local interactions. Integer numerators with positive common denominators."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from or_coherent import *
arms=['null','plant','drift']
cores=['aaabbbaba','aabbaabba']
@lru_cache(None)
def vector(x,mode):
    if mode:
        grams=Counter(x[i:i+mode] for i in range(len(x)-mode+1))
        return dict(grams),sum(grams.values())
    T=Counter(x[i:i+3] for i in range(len(x)-2));N=Counter(x[1:-1])
    D=math.lcm(*N.values());v={}
    for y,n in N.items():
        L=Counter();R=Counter()
        for (a,b,c),k in T.items():
            if b==y:L[a]+=k;R[c]+=k
        assert sum(L.values())==sum(R.values())==n
        for a,c in itertools.product(L,R):
            t=a+y+c
            z=D*T[t]-(D//n)*L[a]*R[c]
            if z:v[t]=z
        assert all(sum(v.get(a+y+c,0) for c in R)==0 for a in L)
        assert all(sum(v.get(a+y+c,0) for a in L)==0 for c in R)
    return v,D*(len(x)-2)
@lru_cache(None)
def prod(x,y,m):
    u,p=vector(x,m);v,q0=vector(y,m)
    if len(u)>len(v):u,v=v,u
    return sum(a*v.get(k,0) for k,a in u.items())
@lru_cache(80000)
def credit(a,b,c,d,m=0):
    A,B,C,D=[vector(x,m)[1] for x in (a,b,c,d)]
    v=prod(a,b,m)*C*D+prod(c,d,m)*A*B-prod(a,c,m)*B*D-prod(b,d,m)*A*C
    return 1+(v>0)-(v<0)
def unit(seq):
    return [credit(*t) for t in zip(seq,seq[1:],seq[2:],seq[3:])]
def generate(U,i,arm):
    out={}
    for run in U:
        x=sd('C',i,run[0],'init').randrange(2)
        for j,a in enumerate(run):
            r=sd('C',i,a)
            if arm=='plant':
                if j:x^=int(r.randrange(4)==0)
            elif arm=='drift':x=int(r.random()<.1+.8*j/(len(run)-1))
            else:x=r.randrange(2)
            out[a]=cores[x]
    return out
def detail(M,X,w,J):
    R=M[w];V=X[w];L=list(keys(R,J,joint(M,'C')))
    stat=[];identical=[];shifts=[Counter(),Counter()];raw=[]
    for i,a in enumerate(J):
        strings=[V[t] for t in window(a)]
        eq=all(X['IT'].get(t)==X['ZL'].get(t) and t in X['IT'] for t in window(a))
        if eq:L[i].append('identical cores');identical.append(a)
        u,v,b=[credit(*strings,m) for m in (0,3,2)]
        for c,z in enumerate((v,b)):shifts[c][str(u)+' to '+str(z)]+=1
        stat.append([F(u,2),F(v,2),F(b,2),int(v!=u),int(b!=u)])
        raw.append([v,b])
    H=[R[a]['h'] for a in J]
    return dict(groups=describe('C',H,[t[0] for t in stat],stat,L),shifts=shifts,identical=identical,raw=raw)
def fun(M,arm,i):
    real=arm=='real';Z={};X={}
    if real:
        _,_,V=project('C')
        for w,R in M.items():X[w]={a:V[w][a] for run in runs(R,'C') for a in run}
    for w,R in M.items():
        U=runs(R,'C')
        if not real:X[w]=generate(U,i,arm)
        J=[a for run in U for a in run[:-3]]
        H=[R[a]['h'] for a in J]
        S=[[X[w][a] for a in run] for run in U]
        nums=[v for L in S for v in unit(L)];wt,d=weights(H)
        g=sd('C',i,w,arm,'disrupt');draws=[];moves=[];reloc=[]
        perms=[list(range(1,len(L)-1)) for L in S]
        for _ in range(199 if real else 39):
            diff=0;places=0;votes=[]
            for P,L in zip(perms,S):
                idx=P.copy();g.shuffle(idx)
                x=[L[0]]+[L[j] for j in idx]+[L[-1]]
                places+=sum(a!=b for a,b in zip(P,idx));diff+=sum(a!=b for a,b in zip(x,L))
                votes.extend(unit(x))
            draws.append(F(sum(t*v for t,v in zip(wt,votes)),2*d));moves.append(diff);reloc.append(places)
        z=assess('C',H,nums,2,draws,moves,real)
        z.update(pool=sum(map(len,perms)),movable=sum(len(L)-2 for L in S if len(set(L[1:-1]))>1),reloc=reloc)
        if real:
            z.update(windows=J,cores=X[w],runs=U,zero=sum(not vector(t,0)[0] for t in X[w].values()))
            z.update(detail(M,X,w,J))
        Z[w]=z
    if real:
        def score(a,I,v):return F(credit(*(X[W[j]][t] for t,j in zip(window(a),v))),2)
        Z['range']=envelope(M,'C',score)
    return Z
def fixtures():
    fixture_dp()
    u,v=cores
    assert vector(u,2)==vector(v,2)==(dict(aa=2,ab=2,ba=2,bb=2),8)
    assert credit(u,u,v,v)==2 and credit(u,v,u,v)==0 and credit(u,u,v,u)==1
    for p,y in [(F(1,4),F(9,16)),(F(1,2),F(1,2))]:
        z=F()
        for t in itertools.product([0,1],repeat=3):
            x=[0]
            for j in t:x.append(x[-1]^j)
            z+=p**sum(t)*(1-p)**(3-sum(t))*F(credit(*(cores[k] for k in x)),2)
        assert z==y
    assert vector('aaaaabb',0)[1]>0 and not vector('a'*16,0)[0]
if __name__=='__main__':run('C',arms,fun,fixtures)
