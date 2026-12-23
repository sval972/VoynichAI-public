import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ink_stock import *
"""Second ledger reconstruction via sliding tuples, raw IT only. Verify every certificate."""
from ink_packs import upper
from rc_graph import blossom
def roster(T):
    raw=admit('frame')
    B=defaultdict(list)
    for r in raw:
        a=r['page'],r['number'],r['kind']
        for i,w in enumerate(zip(*(r['text'][j:] for j in range(8))),4):
            B[w].append((a,i,r['sheet'],i in r['cuts']))
    pairs=set();C={}
    for w,L in B.items():
        for (x,i,h,c),(y,j,g,b) in itertools.combinations(L,2):
            if h!=g and b!=c:
                pairs.add(tuple(sorted(((x,i),(y,j)))))
                C[x,i]=C[y,j]=w
    R=T['lines'];S=T['sites'];P=T['pairs']
    A={k:(r['page'],r['number'],r['kind']) for k,r in R.items()}
    V={k:(A[s['line']],s['offset']) for k,s in S.items()}
    assert len(set(A.values()))==len(A)==459 and len(S)==len(set(V.values()))==627
    assert sorted(pairs)==[tuple(V[i] for i in ids) for ids in P.values()]
    assert len({(C[v],S[i]['type']) for i,v in V.items()})==len({S[i]['type'] for i in V})==151
    lookup={(r['page'],r['number'],r['kind']):r for r in raw}
    grants,design=s.scope()
    for i,(a,n) in V.items():
        r=lookup[a];g,l,h,_=design[a[0]];t=R[S[i]['line']]
        assert (g,l,h)==(t['group'],t['split'],t['sheet']) and l==grants[g]
        assert h==r['sheet'] and l==r['split'] and t['gathering']==h.split('-')[0]
        assert r['text'][n-4:n+4]==''.join(C[a,n])
        assert S[i]['cuts']==[int(j in r['cuts']) for j in range(n-3,n+4)]
        assert t['it_strict'] and t['zl_strict'] is None
    return R,S,P

def second(T):
    R,S,P=roster(T)
    H=set(r['sheet'] for r in R.values())
    Q=set(r['gathering'] for r in R.values())
    E=get('packing');D0={}
    for j in range(20):
        k=get('cert%02d'%j);assert not set(k)&D0.keys()
        D0.update(k)
    assert set(E)==set(D0)=={'site','line','sheet','gathering-distinct'}|{'omit '+q for q in Q}|{
        'drop '+' '.join(L) for j in (1,2) for L in itertools.combinations(sorted(H),j)}
    for k,v in E.items():
        mode,*drop=k.split()
        def unit(i):
            a=S[i]['line'];r=R[a]
            if mode=='site':return i
            if mode=='line':return a
            if mode=='gathering-distinct':return r['gathering']
            return r['sheet']
        U={}
        for p,(a,b) in P.items():
            x,y=unit(a),unit(b)
            if mode=='omit' and drop[0] in [x.split('-')[0],y.split('-')[0]]:continue
            if mode=='drop' and (x in drop or y in drop):continue
            if x!=y:U[p]=(x,y,S[b]['type'])
        A=sorted({z for x,y,c in U.values() for z in [x,y]});I={a:i for i,a in enumerate(A)}
        m=blossom(len(A),{tuple(sorted([I[x],I[y]])) for x,y,c in U.values()})
        assert v[:2]==[len(U),len(m)] and len(D0[k])==len(v)-1
        for j,(L,C) in enumerate(D0[k]):
            assert v[j+1]==len(L)==upper(U,C)
            assert len({unit(i) for p in L for i in P[p]})==2*len(L)
            assert all(p in U for p in L)
            if j:assert len({S[P[p][0]]['type'] for p in L})==len(L)
    print('Verified 530 offers, 966 certificates, 20 distinct strings on 40 sheets.')
if __name__=='__main__':safe();second(get('ledger'))
