import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sp_base import *
from sp_cover import saved,order
import or_scope
def capacity(E):
    D=Counter(x for e in E for x in set(e));G=set()
    for a,b in E:
        # A within-unit offer consumes that unit once. Use one private dummy per vertex.
        G.add(tuple(sorted(((a,0),(b,int(a==b))))))
    Z=o.graph.packing(sorted(G));o.graph.check_pack(sorted(G),Z)
    return dict(n=len(E),edges=len(G),nodes=len(D),maximum=Z['size'],single=sum(a==b for a,b in E),
                max_incident=max(D.values(),default=0),degree=Counter(D.values()),odd=Z['odd'],barrier=len(Z['removed']))
def stats(study,w,E,d):
    g=defaultdict(list)
    for edge in E:
        v=[]
        for a in edge:
            p,n=a.rsplit('.',1);h=d[p][2]
            assert n.isdigit() and a==p+'.'+str(int(n))
            v.append([a,h,q(h)])
        for k,t in enumerate(('line','sheet','gathering')):
            g[t].append(tuple((study,w,t,u[k]) for u in v))
    return {k:capacity(v) for k,v in g.items()}
def test():
    for n in range(1,5):
        L=list(itertools.combinations_with_replacement(range(n),2))
        for i in range(2**len(L)):
            X=[e for j,e in enumerate(L) if i>>j&1]
            v=capacity(X+X[:1])
            assert v['maximum']==max(j for j in range(n+1) if any(all(set(a).isdisjoint(b) for a,b in itertools.combinations(y,2)) for y in itertools.combinations(X,j)))
    d={p:(None,None,'q1-A') for p in ['f1r','f1v']}
    a=stats('fixture','w',[('f1r.1','f1v.1'),('f1r.3','f1v.3')],d)
    assert a['line']['maximum']==2 and a['sheet']['maximum']==1
    assert not list(or_scope.choices(dict(I=[],L=[1,2,3]),dict(I=[1],L=[1,2,3])))
def main():
    d=s.scope()[1];R=order()
    K=json.loads(saved('reports/leaves/offers.json','reports/leaves/intake.json'))
    A=get('graph');Y={}
    for w in W:
        E=[];v=R[w]
        for a,r in v.items():
            if r['z']:
                b=or_scope.step(a)
                assert d[r['p']][2]==r['h']==v[b]['h']
                for i,j,t in or_scope.choices(r,v[b]):
                    if t=='keep':E.append((a,b))
        assert len(E)==(980 if w=='IT' else 413)
        Y['2435'+w]=stats('2435',w,E,d)
        for name,X,J in [('2438',K[w]['records'],K[w]['edges']),('2441',A[w]['T'],A[w]['E'])]:
            assert all(d[x['a'].split('.')[0]][2]==x['h'] for x in X)
            r=stats(name,w,[(X[i]['a'],X[j]['a']) for i,j in J],d)
            ref=get('counts')[w]['base' if name=='2438' else 'retained']
            for t in ('line','sheet'):assert r[t]['maximum']==ref[t+'_matching']['maximum']
            Y[name+w]=r
    for k,v in Y.items():print(k,[[t[x] for x in ('nodes','maximum','max_incident','single')] for t in v.values()])
    put('capacity',Y)
if __name__=='__main__':
    safe();test();main()
