"""Admit occurrences only. No exterior forecasts."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dl_scope import *
import mo_capacity as graph
def occurrences(R,X):
    stock=defaultdict(set);occ={}
    for a,(words,V) in X.items():
        u=R[a];h=u['h']
        for t,x in V.items():
            stock[x].add(h)
            for k in [1,2]:
                if t-1 not in V or t+k not in V:continue
                if k==2 and (t+1 not in V or x==V[t+1]):continue
                c=''.join(words[t:t+k])
                occ[a,t,k]=(tuple(u['stratum']),c,len(x) if k==2 else 0,h)
    return stock,occ
def pairs(R,X):
    S,U=occurrences(R,X);first=[];valid=[];seams=defaultdict(set)
    for (z,c),K in group(U,lambda u:U[u][:2]).items():
        for a in K:
            if a[2]!=1:continue
            for b in K:
                if b[2]!=2:continue
                t=U[b][2];H={U[a][-1],U[b][-1]}
                if len(H)<2:continue
                first.append((a,b))
                if all(S[x]-H for x in (c,c[:t],c[t:])):
                    valid.append((a,b));seams[c].add(t)
    final=sorted((a,b) for a,b in valid if len(seams[U[a][1]])==1)
    return U,first,valid,final
def second(R,X):
    single=defaultdict(list);bank=Counter();u=Counter();cuts=defaultdict(set)
    for a,(_,t) in X.items():
        for i,x in t.items():
            bank[x]+=1;u[x,R[a]['h']]+=1
            if {i-1,i+1}<=t.keys():single[x,tuple(R[a]['stratum'])].append((a,i))
    F0=set();P=set()
    for b,(_,t) in X.items():
        h=R[b]['h']
        for j in t:
            if not set(range(j-1,j+3))<=t.keys() or t[j]==t[j+1]:continue
            l,r=t[j],t[j+1];c=l+r
            for a,i in single[c,tuple(R[b]['stratum'])]:
                k=R[a]['h']
                if h==k:continue
                e=(a,i,1),(b,j,2);F0.add(e)
                if min(bank[v]-u[v,h]-u[v,k] for v in (c,l,r)):
                    P.add(e);cuts[c].add(l)
    return F0,P,{(a,b) for a,b in P if len(cuts[X[a[0]][1][a[1]]])==1}
def component(E):
    G=defaultdict(set)
    for x,y in E:G[x].add(y);G[y].add(x)
    V=set(G);sizes=[]
    while V:
        seen=[V.pop()]
        for i in seen:
            seen.extend(V&G[i]);V-=G[i]
        sizes.append(len(seen))
    UF={x:{x} for x in G}
    for a,b in E:
        z=UF[a]|UF[b]
        for v in z:UF[v]=z
    assert sorted(sizes)==sorted(map(len,set(map(frozenset,UF.values()))))
    return sorted(sizes,reverse=True)
def prepare(R,X):
    U,first,valid,E=pairs(R,X)
    for x,y in zip([first,valid,E],second(R,X)):assert len(x)==len(y) and set(x)==y
    sites=sorted({t for pair in E for t in pair});idx={t:j for j,t in enumerate(sites)}
    groups=sorted(set(U[t][1] for t in sites));keys={v:i for i,v in enumerate(groups)}
    records=[]
    for a,i,k in sites:
        z,c,t,h=U[a,i,k]
        records.append(dict(a=a,i=i,n=k,c=keys[c],h=h,cell=[keys[c],*z],split=R[a]['label'],strict=R[a]['rule']=='strict'))
    edges=[[idx[x],idx[y]] for x,y in E]
    line=sorted({tuple(sorted((x[0],y[0]))) for x,y in E})
    P=graph.packing(line);graph.check_pack(line,P)
    H=set(r['h'] for r in records)
    out=[a for a,b in E if 'q20' not in (q(U[a][-1]),q(U[b][-1]))]
    counts=[len(first),len(valid),len(E),len(groups),len({U[x][:2] for x in sites}),len(sites),len(set(t[0] for t in sites)),
        len(H),len(set(map(q,H))),len(out),len({U[t][1] for t in out})]
    return dict(counts=counts,records=records,edges=edges,components=component(line),packing=P),sites,U
def test_offers():
    R={};X={}
    for i,seq in enumerate(['a xy b','b x y c','x y xy','x x x x','x y xy']):
        a=str(i);R[a]=dict(stratum=['1','H','A'],h='q'+str(i)+'-1')
        v=seq.split();X[a]=(v,dict(enumerate(v)))
    assert pairs(R,X)[3]==[(('0',1,1),('1',1,2))]
    del X['1'][1][2];assert not pairs(R,X)[3]
    assert component([('a','b'),('b','c'),('d','e')])==[3,2]
if __name__=='__main__':
    safe();test_offers()
    if sys.argv[1]=='count':
        begin('countA');M,X=project(True)
        A={w:prepare(M[w],X[w])[0] for w in W}
        save('offers',A)
        for w in W:print(w,A[w]['counts'],A[w]['components'][:3],A[w]['packing']['size'])
        assert [A[w]['counts'] for w in W]==[[598,555,552,72,84,514,420,33,12,159,30],[363,320,320,41,50,288,251,23,10,68,18]]
    else:assert sys.argv[1]=='test'
