"""Independent arithmetic on E2430 certificates. No refitting of old trials."""
import sys,math
from fractions import Fraction as F
from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ap_frame as f,ap_verify as av
def tv(P,R):return sum(max(x-y,0) for x,y in zip(P,R))
def fixed(T,z):
    E,G,I=T
    def val(k):return tv(G,[k*x+(1-k)*y for x,y in zip(E,I)])
    a,b=map(F,z['interval']);d=F(z['distance'])
    assert 0<=a<=b<=1 and val(a)==val(b)==d and float(d)==z['tv']
    # One-sided derivatives for the entire minimizing interval.
    for k in [a,b]:
        terms=[(g-i-k*(e-i),i-e) for e,g,i in zip(*T)]
        left=sum(l for r,l in terms if r>0 or r==0 and l<0)
        right=sum(l for r,l in terms if r>0 or r==0 and l>0)
        if k==a and k>0:assert left<0
        if k==b and k<1:assert right>0
        assert (left<=0 or k==0) and (right>=0 or k==1)
def certificate(parts,z):
    s=list(map(F,z['score']));lam=list(map(F,z['mix']))
    assert min(s+lam)>=0 and max(s+lam)<=1
    def score(x):return sum(a*b for a,b in zip(s,x,strict=True))
    lower=sum(score(g)-max(score(e),score(i)) for e,g,i in parts)
    residual=[F(0)]*len(s)
    for L,t in zip(lam,parts,strict=True):
        for j,(e,g,i) in enumerate(zip(*t)):residual[j]+=g-L*e-(1-L)*i
    upper=sum(x for x in residual if x>0)
    assert max(lower,0)==F(z['lo'])<=upper==F(z['hi']) and sum(residual)==0
    assert (upper-max(lower,0)<=F(1,10**8))==z['tight']
def original(R):
    H=Counter(r['h'] for r in R)
    V=[[F(0)]*25 for _ in range(3)]
    for r in R:
        for j,a in enumerate(r['A']):
            u=0 if not j else 1 if j-1==r['rank'] else 2
            V[u][f.ABC.index(a)]+=F(1,len(H)*H[r['h']]*(1 if u!=2 else r['cuts']-1))
    return V
def region(R,z,M):
    T=original(R);o=z['original']
    fixed(T,o['fixed'])
    assert o['roles']==[list(map(float,t)) for t in T]
    S,V=av.rows(R,None,False)
    assert set(z['regions'])==set(M['main']['omit'])|{'all'}
    for k,t in z['regions'].items():
        H=sorted(h for h in S if k not in (h,h.partition('-')[0]))
        def scaled(P):return [[x/len(H) for x in v] for v in P]
        P=[scaled(S[h]) for h in H]
        C=[scaled(V[j]) for j in sorted(V) if j[0] in H]
        fixed([[sum(v) for v in zip(*r)] for r in zip(*P)],t['fixed'])
        certificate(P,t['sheet']);certificate(C,t['cell'])
        assert F(t['cell']['lo'])<=F(t['sheet']['hi']) and F(t['sheet']['lo'])<=F(t['fixed']['distance'])
    for name in ['main','side']:
        S,V=av.rows(R,None,name=='side')
        U,_=av.fit(*reversed(av.scale(S)))
        d=defaultdict(list)
        for (h,l,b),T in V.items():
            q=h.partition('-')[0]
            for k in ['all','sheet '+h,'gathering '+q,'width '+str(l)]:
                d[k].append((U[q],T))
        for k,parts in d.items():
            m=sum(sum(t[0]) for _,t in parts)
            for a,letters in [('full',f.ABC),('o','o'),('q','q'),('rest',f.ABC.replace('o','').replace('q',''))]:
                e,g,i=[sum(s[j]*T[r][j] for s,T in parts for j,c in enumerate(f.ABC) if c in letters)/m for r in range(3)]
                assert z[name]['terms'][k][a]==list(map(float,[e,g,i,g-e,g-i]))
        for label in ['train','validation']:
            item=z[name]['terms']['split '+label]
            Y=[[F(0)]*25 for _ in range(3)]
            for (h,l,b),T in V.items():
                for role,v in enumerate(T):
                    obs=[(r['label'],r['A'][j]) for r in R if r['h']==h and (not b or b==r['p'])
                         for j in range(r['cuts']) if r['L'][j]==l and (0 if not j else 1 if j==1+r['rank'] else 2)==role]
                    for a in range(25):Y[role][a]+=sum(v)*obs.count((label,f.ABC[a]))/len(obs)
            assert item['mass']==[float(sum(y)) for y in Y]
            for flag,letters in [('full',f.ABC),('o','o'),('q','q'),('rest',f.ABC.replace('o','').replace('q',''))]:
                x=[F(0)]*3
                for (h,l,b),T in V.items():
                    for role,v in enumerate(T):
                        obs=[(r['label'],r['A'][j]) for r in R if r['h']==h and (not b or b==r['p'])
                             for j in range(r['cuts']) if r['L'][j]==l and (0 if not j else 1 if j==1+r['rank'] else 2)==role]
                        x[role]+=sum(v)*sum(U[f.q(h)][f.ABC.index(a)] for lab,a in obs if lab==label and a in letters)/len(obs)
                e,g,i=[y/sum(t) for y,t in zip(x,Y)]
                assert item[flag]==list(map(float,[e,g,i,g-e,g-i]))
def check_sample(n,k,z):
    if k is None:assert z is None;return
    j,p=z
    miss=lambda a:F(math.comb(n-a,k),math.comb(n,k))
    assert miss(j)<=F(1,20)<miss(j-1) and p==float(miss(j))
def order(t,loss,m):
    d=sorted(loss.values(),reverse=True);n=len(d)
    assert t['n']==n and sum(d)==F(t['possible'])
    k=t['k'];j=t['protect']
    assert [loss[i] for i in t['order']]==[v for v in d if v>0]
    if k is None:assert sum(d)<=m
    else:assert sum(d[:k-1])<=m<sum(d[:k])
    assert sum(d[j:])<=m and (j==0 or sum(d[j-1:])>m)
    check_sample(n,k,t['sample'])
def markers(w,R,Z,shared):
    M=f.ratings(w)
    X=[[F(M[r['h']][c]) for c in r['A']] for r in R]
    H=[r['h'] for r in R];J=[r['rank']+1 for r in R]
    L=[[j for j in range(1,r['cuts']) if j!=J[i] and r['L'][j]==r['L'][J[i]]] for i,r in enumerate(R)]
    def ordinary(i,j):return (sum(X[i][1:])-X[i][j])/(len(X[i])-2)
    def avg(ids,cuts,mode='all'):
        cnt=Counter(H[i] for i in ids)
        E=G=I=F(0)
        for i in ids:
            a=X[i];j=cuts[i];den=len(cnt)*cnt[H[i]]
            e=a[0];g=a[j];u=ordinary(i,j)
            if mode=='trim':u=(sum(a[1:-1])-g)/(len(a)-3)
            if mode=='match':u=mean(a[t] for t in L[i])
            E+=e/den;G+=g/den;I+=u/den
        return E,G,I
    full=list(range(len(R)));rows=[i for i in full if L[i]]
    def without(ids,k):return [i for i in ids if H[i]!=k and H[i].partition('-')[0]!=k]
    def check(z,ids,mode='all'):
        e,g,i=avg(ids,J,mode)
        assert z==[len(ids),len(set(H[i] for i in ids)),*map(float,[e,g,i,g-i])]
    T=Z['scalar']
    check(T['original'],full);check(T['rows'],rows)
    check(T['sheets'],[i for i in full if H[i] in {H[j] for j in rows}])
    check(T['certain'],[i for i in rows if R[i]['uncertain']==0],'match')
    check(T['common'],[i for i in rows if f.key(R[i]) in shared],'match')
    check(T['nonfinal'],rows,'trim');check(T['matched'],rows,'match')
    for k,t in T['oms'].items():check(t,without(rows,k),'match')
    def margin(x,name):
        e,g,i=x
        return (g-i)*3-2*(e-i) if name=='band' else e-i-F(1,20)
    for rule in ['adjacent','wide']:
        frames=Z[rule]['frames']
        assert set(frames)=={'all'}|set(H)|{h.split('-')[0] for h in H}
        for k,U in frames.items():
            ids=without(full,k);X0=avg(ids,J);count=Counter(H[i] for i in ids)
            for a,t in U.items():
                m=margin(X0,a);assert m==F(t['margin'])
                losses={};sheets=defaultdict(F)
                for i in ids:
                    js=[j for j in range(2,len(X[i])-1) if j!=J[i] and (rule=='wide' or abs(j-J[i])==1)]
                    if not js:continue
                    def val(j):return margin((X[i][0],X[i][j],ordinary(i,j)),a)
                    losses[i]=(val(J[i])-min(val(j) for j in [*js,J[i]]))/(count[H[i]]*len(count))
                    sheets[H[i]]+=losses[i]
                for u,b in [('rows',losses),('sheets',sheets)]:
                    y=t[u];order(y,b,m)
                    if y['k'] is None:continue
                    idx=J.copy();moved=set()
                    for i,j in y['attain']:
                        assert i in losses and idx[i]==J[i] and 2<=j<len(X[i])-1 and j!=J[i]
                        assert rule=='wide' or abs(j-J[i])==1
                        idx[i]=j;moved.add(i if u=='rows' else H[i])
                    T1=avg(ids,idx)
                    assert len(moved)==y['k'] and list(map(str,T1))==y['changed'] and margin(T1,a)<0
        for u,t in Z[rule]['overall'].items():
            K=[a[u]['k'] for v in frames.values() for a in v.values()]
            assert t['n']==frames['all']['sep'][u]['n'] and t['total']==len(K)
            assert t['impossible']==K.count(None) and t['k']==min(filter(None,K),default=None)
            check_sample(t['n'],t['k'],t['sample'])
if __name__=='__main__':
    f.safe()
    if sys.argv[1:]==['test']:
        import ap_mixture as a
        t=[[F(int(x),10) for x in u] for u in ['523','226','253']]
        fixed(t,a.fixed(t));certificate([t],a.free([t]))
        check_sample(10,1,[10,0.])
    elif sys.argv[1:]==['verify']:
        f.check('lock');f.check('split_fix')
        B=f.read(False);M=f.get('measurement');A=f.get('geometry');Z=f.get('moves')
        shared=set.intersection(*({f.key(r) for r in R if r['L'][f.gi(r)] in [l for j,l in enumerate(r['L'][1:-1],1) if j!=f.gi(r)]} for R in B.values()))
        for w in f.W:
            region(B[w],A[w],M[w]);markers(w,B[w],Z[w],shared)
        f.put('independent',{'A':True,'B':True,'C':True,'D':True})
    else:raise ValueError
