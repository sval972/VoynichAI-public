"""Fresh allowlisted projection. No earlier study outputs."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rf_common import *
import rf_join as joins
import mo_capacity
from functools import lru_cache
D=s.ROOT/'reports/ordered'
def read(k):return json.loads((D/(k+'.json')).read_bytes())
def save(k,v):
    data=src.encode(v)
    with (D/(k+'.json')).open('xb') as f:f.write(data)
    assert data==(D/(k+'.json')).read_bytes()
def begin(k):(D/(k+'.start')).touch(exist_ok=False)
def guard(*names):
    for k in names:
        for path,d in read(k).items():assert hashlib.sha256((s.ROOT/path).read_bytes()).hexdigest()==d
def addr(p,n):return p+'.'+str(n)
def step(a,j=1):
    p,n=a.split('.')
    return addr(p,int(n)+j)
def order(a):
    p,n=a.split('.');return p,int(n)
def projection(ix,design,mode):
    M,L,Y=joins.frame(ix,design,0)
    R={};V={}
    for m,y in zip(M,Y,strict=True):
        p,n=m['p'],m['n']
        for i in (n,n+1):
            a=addr(p,i);r,x,z=ix[p,i];ls=list(map(len,r['segments']));b=r['boundaries']
            assert len(b)==len(ls)-1 and all(ls) and set(b)<={'certain','uncertain'}
            I=[k for k in range(1,len(b)) if b[k-1:k+1]==['certain']*2]
            if a not in R:
                R[a]=dict(p=p,n=i,h=m['h'],d=m['d'],section=m['section'],var=m['var'],label=x.label,
                    strict=z=='strict',opening=x.opening,end=x.end,L=ls,I=I,z=None)
                if mode=='A':V[a]={k:r['segments'][k] for k in I}
                if mode=='C' and sum(ls)>=24:V[a]=''.join(r['segments'])[4:-4]
        R[addr(p,n)]['z']='break' if y else 'inside'
    return R,L,V
def project(mode='mask'):
    guard('scope')
    R,L,V=collect(projection,mode)
    J={w:[dict(p=r['p'],n=r['n']) for r in R[w].values() if r['z']] for w in W}
    Y={w:[int(r['z']=='break') for r in R[w].values() if r['z']] for w in W}
    joins.verify(J,L,Y)
    assert [len(J[w]) for w in W]==[2135,1283]
    if mode!='mask':assert R==read('roster') and L==read('exposure')
    return R,L,V
def starts(r,g=1):
    return list(itertools.accumulate([0]+[v+g for v in r['L'][:-1]]))
def choices(u,l):
    X=starts(u);Y=starts(l)
    for i in l['I']:
        if i not in u['I']:continue
        ds={j:abs(X[j]-Y[i]) for j in u['I']}
        J=[j for j in ds if ds[j]==min(ds.values())]
        j=J[0]
        yield i,j,('tie' if len(J)>1 else 'agree' if i==j else 'unequal' if u['L'][i]!=u['L'][j] else 'keep')
def robust(u,l,i,j):
    I=u['I'];k=I.index(j)
    for g,t in itertools.product([0,2],[-1,1]):
        X=starts(u,g);y=starts(l,g)[i]-t
        if k and X[I[k-1]]+X[j]>=2*y:return False
        if k+1<len(I) and X[I[k+1]]+X[j]<=2*y:return False
    return True
def disjoint(A,n):
    used=set();keep=[]
    for a in sorted(set(A),key=order):
        s0={step(a,i) for i in range(n)}
        if used.isdisjoint(s0):keep.append(a);used.update(s0)
    return keep
def window(a):return [step(a,i) for i in range(4)]
def runs(R,k):
    U={a for a,r in R.items() if k=='B' or sum(r['L'])>=24}
    out=[]
    for a in sorted(U,key=order):
        if step(a,-1) in U and R[step(a,-1)]['z']=='inside':continue
        v=[a]
        while R[v[-1]]['z']=='inside' and step(v[-1]) in U:v.append(step(v[-1]))
        if len(v)>=4:out.append(v)
    return out
def cases(R,k):
    out={}
    for run in runs(R,k):
        for a in run[:-3]:
            I=sorted(set.intersection(*(set(R[t]['I']) for t in window(a)))) if k=='B' else []
            if k=='C' or len(I)>=3:out[a]=I
    return out
def joint(M,k):
    a,b=[cases(M[w],k) for w in W]
    U={x:sorted(set(a[x])&set(b[x])) for x in sorted(a.keys()&b.keys(),key=order)}
    return {x:i for x,i in U.items() if k=='C' or len(i)>=3}
def count(R,A,n):
    H={R[a]['h'] for a in A}
    return [len(A),len(set(A)),len(H),len(set(map(q,H))),sum(q(R[a]['h'])!='q20' for a in A),len(disjoint(A,n))]
def layout(R,P):
    flags=['red','gap','top','ambiguous','multiple']
    def tag(a):
        z=order(a)
        if z not in P:return 'unmapped'
        return '+'.join(k for k,b in zip(flags,P[z],strict=True) if b) or 'ordinary'
    drops=Counter();O=[]
    for a,r in R.items():
        if not r['z']:continue
        b=step(a);l=R[b]
        for i,j,state in choices(r,l):
            drops[state]+=1
            if state!='keep':continue
            t=step(a,-1);sham=[]
            while t in R and R[t]['z']:
                if {i,j}<=set(R[t]['I']):sham.append(t)
                t=step(t,-1)
            O.append(dict(a=a,i=i,j=j,h=r['h'],q=q(r['h']),p=r['p'],join=r['z'],direction='earlier' if j<i else 'later',
                equal=l['L'][i]==r['L'][j],certain=robust(r,l,i,j),pitch=tag(a)+'/'+tag(b),sham=sham))
    def stats(T):
        A=[x['a'] for x in T]
        return count(R,A,2)+[sum(len(x['sham']) for x in T),sum(x['equal'] for x in T)]
    S={}
    for key0 in ['direction','h','q','join','pitch','all']:
        for name,T in group(O,lambda x:x.get(key0,'all')).items():
            for mode,subset in [('full',T),('ordinary',[x for x in T if x['pitch']=='ordinary/ordinary'])]:
                S[' '.join([key0,name,mode])]=[stats([x for x in subset if (not c or x['certain']) and (not b or x['sham'])]) for c,b in [(0,0),(1,0),(0,1),(1,1)]]
    return O,dict(loss=drops,stats=S)
def verify(R,k):
    # Separate enumeration across addresses, including the original holes.
    if k=='A':
        out=[];bad=0
        for a,u in R.items():
            if not u['z']:continue
            l=R[step(a)]
            for i in set(u['I'])&set(l['I']):
                def nearest(g,t):
                    dist=sorted((abs(sum(u['L'][:j])-sum(l['L'][:i])+g*(j-i)+t),j) for j in u['I'])
                    if len(dist)==1 or dist[0][0]<dist[1][0]:return dist[0][1]
                j=nearest(1,0)
                if j is None or i==j:continue
                bad+=1
                if u['L'][i]==u['L'][j]:
                    out.append((a,i,j,all(nearest(g,t)==j for g,t in itertools.product([0,2],[-1,1]))))
        return set(out),bad
    out={}
    for a in R:
        J=window(a)
        if not all(t in R and R[t]['z']=='inside' for t in J[:-1]):continue
        if k=='B':
            I=[i for i in R[a]['I'] if all(i in R[x]['I'] for x in J[1:])]
            if len(I)>=3:out[a]=I
        elif min(sum(R[x]['L']) for x in J)>=24:out[a]=[]
    return out
def support(k,M):
    S={};T={}
    if k=='A':
        n,P=mo_capacity.geometry();assert n==115
        for w,R in M.items():
            O,T[w]=layout(R,P);a,b=verify(R,k)
            assert len(O)==len(a) and {(x['a'],x['i'],x['j'],x['certain']) for x in O}==a
            S[w]=[b]+T[w]['stats']['all all full'][0]
        assert [S[w][:6]+[S[w][-1]] for w in W]==[[4979,980,697,42,13,482,254],[2042,413,317,34,13,182,100]]
    else:
        for w,R in M.items():
            A=cases(R,k);assert A==verify(R,k)
            S[w]=count(R,A,4)+[sum(map(len,A.values()))]
            T[w]=Counter(str(len(v)) for v in runs(R,k))
        C=joint(M,k);S['joint']=count(M['IT'],C,4)
        assert [S[w] for w in W]==([[771,771,40,13,533,316,4543],[171,171,22,10,117,91,729]] if k=='B' else
               [[750,750,40,13,512,311,0],[254,254,30,12,182,134,0]])
        assert S['joint'][:4]==[161,161,20,8] if k=='B' else S['joint'][:3]==[248,248,29]
    return dict(summary=S,details=T)
def test_scope():
    joins.testB()
    def row(x):return dict(L=x,I=list(range(1,len(x)-1)),z='inside')
    u=row([5]+[3]*7+[6]);l=row([5,5,6,3,3,3,5])
    assert (3,4,'keep') in list(choices(u,l)) and not robust(u,l,3,4)
    assert (3,5,'keep') in list(choices(u,dict(l,L=[6,6,6,3,3,3,5])))
    # At g=1 the nominal nearest is index 4. Shorter actual lower advances at fixed
    # upper geometry can instead select index 3 (upper letters width 1.5).
    assert min(u['I'],key=lambda i:abs(starts(u)[i]*3-i-2*starts(l)[3]))==3
    R={addr('x',i):row([5]*6) for i in range(1,8)}
    assert len(cases(R,'B'))==4 and len(disjoint(cases(R,'C'),4))==1
    R['x.3']['I']=[1,4];assert len(cases(R,'B'))==1 and len(cases(R,'C'))==4
    R['x.3']['z']='break';assert len(cases(R,'C'))==1
if __name__=='__main__':
    safe();k=sys.argv[1]
    if k=='test':test_scope()
    elif k=='count':
        guard('scope');begin('count')
        M,L,V=project();assert not any(V.values())
        save('roster',M);save('exposure',L)
    else:
        assert k in ('A','B','C');guard('scope','intake')
        z=support(k,read('roster'));print(z['summary']);save('support'+k,z)
