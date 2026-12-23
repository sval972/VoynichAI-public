"""Read-only checks of E2430 completed tables, exact LP witnesses and legacy anchors."""
import sys
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ap_frame as f,ap_compare as p,ap_tables,ap_check_calls
def exact(parts,rec):
    s=list(map(F,rec['score']));x=list(map(F,rec['mix']))
    assert all(0<=v<=1 for v in s+x) and len(s)==25
    v=[F(0)]*25
    for r,(e,g,i) in zip(x,parts,strict=True):
        a=p.dot(e,s);b=p.dot(i,s)
        assert (1-r)*b+r*a==max(a,b)
        for j in range(25):v[j]+=g[j]-r*e[j]-(1-r)*i[j]
    assert sum(v)==0 and sum(map(abs,v))==2*p.dot(v,s)==2*F(rec['hi'])==2*F(rec['lo'])
def run():
    f.safe()
    for k in ('lock','split_fix','cal_lock'):f.check(k)
    assert f.get('verified_native')['ok'] and all(f.get('independent').values())
    ap_check_calls.check()
    B=f.read(False)
    assert f.census(B)==f.get('support')
    for w,R in B.items():
        z=f.get('geometry')[w];T=f.get('exact_'+w)
        C=f.cells(R);weights=p.weights(C);A=p.sample(R,None)
        M,D=p.vectors(C,A,25)
        assert set(T)==set(z['regions'])
        for k,U in T.items():
            H=sorted(h for h in M if k not in (h,f.q(h)))
            exact([[[F(v,D*len(H)) for v in a] for a in M[h]] for h in H],U['sheet'])
            exact([[[weights[c]*F(sum(A[i][j]==v for i,j in ids),len(H)*len(ids)) for v in range(25)] for ids in t]
                   for c,t in C.items() if c[0] in H],U['cell'])
        for name,t in f.get('measurement')[w].items():
            assert not t['call'] and not any(x['complement_equal'] for x in t['swap'])
            assert all(20*x['inclusive']>len(x['cmp']) for x in t['swap'])
        for r,letters in enumerate(z['original']['roles']):
            # Compare the published five-place fractions directly. Rounding
            # .02045 to 2.05% a second time differs from the full IT value.
            expected={'IT':[[19500,18651],[37594,2045],[12440,11250]],'ZL':[[12087,26598],[24882,3776],[14451,12532]]}
            assert [round(letters[f.ABC.index(a)]*100000) for a in 'oq']==expected[w][r]
        old={'IT':[57169,52859,41088],'ZL':[57075,53807,38151]}
        assert [round(v*100000) for v in f.get('moves')[w]['scalar']['original'][2:5]]==old[w]
    assert (f.D/'tables.md').read_text(encoding='utf8')==ap_tables.render()
    print('Verified saved gates, exact certificates, prior anchors and tables')
if __name__=='__main__':run()
