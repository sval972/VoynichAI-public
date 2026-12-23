import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sp_base import *
from sp_cover import saved
import dl_leaves as dl
def calc(I,H):
    # All legal subsets including the empty set, by independent take-or-skip recursion
    if not I:return {()}
    a,*rest=I
    return calc(rest,H)|{(a,)+u for u in calc([i for i in rest if H[a].isdisjoint(H[i])],H)}
def second(I,H):
    L=[()]
    for size in range(1,len(I)+1):
        ok=[]
        for sub in itertools.combinations(I,size):
            used=set()
            for v in sub:
                if used&H[v]:break
                used|=H[v]
            else:ok.append(sub)
        if not ok:break
        L.extend(ok)
    return set(L)
def main():
    g,d=s.scope()
    b=saved('results/preparation/phase1/herbal_geometry.json')
    assert hashlib.sha256(b).hexdigest()=='fa679a9803eb8eeb23de9208a671cb54038564ff86a8c559d26ac870f959852b'
    L,links=dl.data()
    P={}
    for t in json.loads(b)['pages']:
        a=t['page'];n=t['leaf'];group0,label,h,w=d[a]
        assert a==dl.face(n,t['side']) and a not in P and group0 in g and g[group0]==label==t['split']
        assert n in t['sheet'] and t['individual_canvas'] and t['shared_metadata']
        i,j=t['records'];assert i[0]=='IT' and j[0]=='ZL' and i[1:3]==j[1:3] and i[1]==w
        if n in L:assert L[n]['h']==h and L[n]['cell']==[q(h),w,'H',i[2]] and L[n]['label']==label
        P[a]=h
    Y=sorted(i for i in links if set(dl.link(i))<=P.keys())
    assert Y==sorted(i for i in L if i+1 in L and L[i]['cell']==L[i+1]['cell'] and set(dl.link(i))<=P.keys())
    X=[i for i in Y if dl.ok10(L,i)]
    H={i:{P[p] for p in dl.link(i)} for i in Y}
    Q={i:q(P[dl.face(i,'r')]) for i in Y}
    assert all(set(map(q,h))=={Q[i]} for i,h in H.items())
    S=sorted(set(P.values()));A=sorted(set(map(q,S)))
    assert (len(P),len(S),len(Y),len(X),len(set(Q.values())))==(80,25,18,9,7)
    R=calc(Y,H);assert R==second(Y,H) and max(map(len,R))==9
    T=calc(X,H);assert T=={u for u in R if set(u)<=set(X)}==second(X,H)
    out=dict(side={p:[h,d[p][1]] for p,h in P.items()},endpoints={i:dl.link(i) for i in Y},ten=X)
    for tag,U,V in [('all',Y,R),('ten',X,T)]:
        C=defaultdict(dict)
        def store(mode,k,I):
            allowed=set(I)
            r=[u for u in V if set(u)<=allowed]
            rec=Counter(map(len,r));best=max(rec)
            assert rec==Counter(map(len,calc(I,H))) and best==len(dl.pack(L,I))
            nq=len({Q[i] for i in I})
            C[mode][k]=dict(links=len(I),max=best,sizes=rec,gatherings=nq,tail=[str(F(1,2**j)) for j in range(nq,-1,-1)])
        store('none','all',U)
        for p in P:store('side',p,[i for i in U if p not in dl.link(i)])
        for h in S:
            store('sheet',h,[i for i in U if h not in H[i]])
            for a in A:
                if a!=q(h):store('two',h+' '+a,[i for i in U if h not in H[i] and Q[i]!=a])
        for a in A:store('gathering',a,[i for i in U if Q[i]!=a])
        out[tag]=C
        print(tag,[(k,dict(Counter(u['max'] for u in z.values())),dict(Counter(u['gatherings'] for u in z.values()))) for k,z in C.items()],len(V))
    put('visual',out)
if __name__=='__main__':
    safe();main()
