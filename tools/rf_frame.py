"""Single-member frames. No retained form during admission."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rf_common import *
import mo_rank as old,mo_scope as prev,mo_capacity as cap
def sites(a,base,letters):
    t=[];A=[];n=0
    for j,x in enumerate(a['segments']):
        members=[i for i,c in enumerate(x) if c in 'pfkt']
        base+=len(members)
        if len(members)==1 and j and a['boundaries'][j-1:j+1]==['certain','certain']:
            k=members[0]
            t.append(dict(frame=x[:k]+'*'+x[k+1:],rank=base,seg=j,L=n+k))
            if letters:A.append(x[k])
        n+=len(x)
    return t,A,base
def frame(ix,design,letters):
    M,L,_=old.frame(ix,design,False)
    X=[];A=[]
    for i,u in enumerate(M):
        p,n=u['p'],u['n']
        def row(j):return ix[p,n+j]
        third=link(ix,p,n+1)=='inside' and not row(2)[1].end and row(2)[2] in ('strict','spacing')
        def width(j):
            a=row(j)[0];return [sum(map(len,a['segments'])),len(a['boundaries'])]
        before=width(-1) if u['prev'] and row(-1)[2] in ('strict','spacing') else None
        S=[];r=0
        for j in range(2+third):
            v,z,r=sites(row(j)[0],r,letters)
            if j==1:assert r==sum(u['totals'])
            S.append(v);A.extend(z)
        X.append(dict(sites=S,before=before,after=width(1),**{k:v for k,v in u.items() if k!='sites'}))
    return [X,M],L,A
def read(letters):
    check('scopeA')
    U,L,A=collect(frame,letters)
    assert {w:t for w,(x,t) in U.items()}==prev.get('maskA') and L==prev.get('exposureA')
    return {w:t[0] for w,t in U.items()},A
def flatten(M):
    return [dict(t,o=i,j=j,h=u['h'],strata=(u['d'],u['section'],u['var'])) for i,u in enumerate(M) for j,L in enumerate(u['sites']) for t in L]
def blocks(S,roles=(0,1),cond=lambda x:True):
    B=defaultdict(lambda:[[] for j in roles])
    for i,x in enumerate(S):
        if x['j'] in roles and cond(x):B[x['o'],x['frame']][roles.index(x['j'])].append(i)
    return {k:t for k,t in B.items() if all(t)}
def support(S,B):
    V=[v for t in B.values() for l in t for v in l];H={S[i]['h'] for i in V}
    return [len(B),sum(len(a)*len(b) for a,b in B.values()),*[sum(len(z) for z in row) for row in zip(*B.values())],
        len({o for o,a in B}),len(H),len(set(map(q,H))),len({a for o,a in B})]
def check_counts(M):
    S=flatten(M);B=blocks(S)
    V=[(i,j) for u in M for i in u['sites'][0] for j in u['sites'][1] if i['frame']==j['frame']]
    assert len(V)==support(S,B)[1]
    t=[u for u in M if len(u['sites'])==3];T=flatten(t)
    A=[len(t)]+[len(set(i for i,a in blocks(T,js))) for js in [(0,1),(1,2),(0,1,2)]]
    Y=blocks(S,cond=lambda x:q(x['h'])!='q20')
    G=group([v for v in S if v['j']<2],lambda x:(x['frame'],x['strata']))
    cross=Counter(int(a['rank']==b['rank']) for v in G.values() for a in v if not a['j'] for b in v if b['j'] and a['h']!=b['h'])
    return dict(n=len(M),within=support(S,B),outside=support(S,Y),three=A,cross=[sum(cross.values()),cross[1]],
         sites=[sum(v['j']==j for v in S) for j in [0,1]],frames=len(set(v['frame'] for v in S if v['j']<2)))
def span(L,s,N,r,b):return L-1-b*N-.5*r,1+b*L+.5*s-N
def geometry(M,X):
    def label(u):
        a=(u['p'],u['n'])
        if a not in X:return 'unmapped'
        red,gap,top,amb,dup=X[a]
        return 'top' if top else 'multiple' if dup else 'red' if red else 'large' if gap else 'ambiguous' if amb else 'ordinary_proxy'
    R=[u for u in M if u['before']]
    out={}
    for b in (1,1.5,2):
        for name in ['all','ordinary_proxy','red','large','top','ambiguous','unmapped','multiple']:
            V=[u for u in R if name=='all' or label(u)==name]
            results={}
            for kind in ['before','after']:
                T={}
                for u in V:
                    low=set();high=set()
                    for v in u['sites'][0]:
                        l,h=span(v['L'],v['seg'],*u[kind],b)
                        if l>0:high.add(v['seg'])
                        if h<0:low.add(v['seg'])
                    if low and high:T[key(u)]=(low,high,u['h'])
                results[kind]=T
                if kind=='after':
                    P=results['before'];J=P.keys()&T.keys()
                    def summary(A):
                        H={h for a,d,h in A.values()}
                        return [sum(len(a)*len(d) for a,d,h in A.values()),sum(min(len(a),len(d)) for a,d,h in A.values()),len(A),len(set(k[0] for k in A)),len(H),len(set(map(q,H)))]
                    out[str(b)+' '+name]=[len(V),summary(P),summary(T),len(J),sum(len(P[k][0]&T[k][0])*len(P[k][1]&T[k][1]) for k in J)]
    return dict(labels=Counter(map(label,M)),eligible=len(R),result=out)
def testA():
    old.testA();ix,P=test()
    M,L,A=frame(ix,P,True)
    assert M[0][0]['sites'][0][0]['frame']=='c*h'
    assert sites({'segments':['a','pk','t','f','a'],'boundaries':['certain']*4},0,False)[0]==[dict(frame='*',rank=3,seg=2,L=3),dict(frame='*',rank=4,seg=3,L=4)]
    assert span(20,4,17,3,1)==(.5,6) and span(20,4,17,3,1.5)==(-8,16)
    assert [20<17+overhang for overhang in [0,4]]==[False,True]
if __name__=='__main__':
    safe();testA()
    if sys.argv[1]=='count':
        start('countA');M,A=read(False);assert not any(A.values())
        N,X=cap.geometry();assert N==115
        V={w:check_counts(R) for w,R in M.items()};print(V)
        put('maskA',M);put('supportA',V);put('room',{w:geometry(R,X) for w,R in M.items()})
    else:assert sys.argv[1]=='test'
