import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opens_mask import *
import mo_capacity as cap

def status(v):
    if v is None:return 'unmapped'
    red,gap,top,amb,dup=v
    return ('top' if top else 'multiple' if dup else 'red' if red else 'large' if gap
            else 'ambiguous' if amb else 'ordinary_proxy')

def row(a,X):
    v=X.get(a[:2])
    if v is None:return ('missing',False,False,False,False,False)
    return (''.join(str(int(u)) for u in v[:3]),any(v[:3]),v[3],v[4],True,any(v[:3]) and not any(v[3:]))

def count(M,X,g):
    T=g['T'];E=g['E']
    A={tuple(T[i]['o']):T[i]['h'] for e in E for i in e}
    assert len(A)==len({a[:2] for a in A})
    V={a:row(a,X) for a in A}
    def take(keys):
        return [len(keys),len({A[a] for a in keys}),len({q(A[a]) for a in keys})]
    Z={};H=set(A.values())
    for name,j in zip(('union','ambiguous','multiple','mapped','clean'),range(1,6)):
        U=[a for a in A if V[a][j]]
        rows=[]
        for h in H:
            b=[a for a in U if A[a]!=h]
            n=sum(u!=h for u in A.values())
            rows.append([*take(b),n,len(b)/n])
        Z[name]=dict(all=take(U),omit=[[min(t),max(t)] for t in zip(*rows)])
        assert Z[name]['omit'][0][0]==len(U)-max(Counter(A[a] for a in U).values(),default=0)
    Z['venn']=Counter(v[0] for v in V.values())
    Z['priority']=Counter(status(X.get(a[:2])) for a in A)
    Z['ambiguous_no_cue']=sum(v[2] and not v[1] for v in V.values())
    Z['multiple_no_cue']=sum(v[3] and not v[1] for v in V.values())
    Z['ordinary_clear']=sum(v[4] and not any(v[1:4]) for v in V.values())
    Z['total']=take(A)
    assert sum(Z['venn'].values())==len(A)
    assert Z['union']['all'][0]==sum(n for u,n in Z['venn'].items() if '1' in u)
    return Z

def checkwidth():
    # Positions in one direction. Model includes independent origin error per prediction.
    for L,s,N,r in [(2,1,5,2),(4,1,6,2),(1,1,9,4)]:
        for b in [1,1.5,2]:
            lo=N-1-(b*L+.5*s+1);hi=b*N+.5*r+1-(L-1)
            R=[a*N+c*r+e-d*L-f*s-g for a,d in itertools.product([1,b],repeat=2)
                for c,f in itertools.product([0,.5],repeat=2) for e,g in itertools.product([-1,1],repeat=2)]
            assert (min(R),max(R))==(lo,hi)
            if (L,N,b)==(2,5,1):assert lo>0
            if (L,N,b)==(2,5,2):assert lo<0

def run():
    M=mask();N,X=cap.geometry();assert N==115
    C=old.get('capacity');R=json.loads((s.ROOT/'reports/recurring/room.json').read_bytes())
    Z={}
    for w in W:
        assert Counter(status(X.get(old.key(t)[:2])) for t in M[w])==R[w]['labels']
        assert cap.proxy(M[w],X)==C[w]['proxy']
        for mode in ['F','G']:
            g=get('mask'+mode)[w];v=make(M[w],mode)
            assert g['T']==v['T'] and g['E']==[list(t) for t in v['E']]
            z=count(M[w],X,g);Z[w+mode]=z
            print(w,mode,z['total'],z['venn'],z['union'],z['priority'])
    put('proxies',Z)
if __name__=='__main__':
    safe();checkwidth();run()
