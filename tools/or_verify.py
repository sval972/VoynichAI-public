"""Read only. Validate sealed receipts without rerunning source readers or scores."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from or_tables import *
def pack(A,n):
    # Matching lower certificate and hitting-set upper certificate.
    P=disjoint(A,n)
    U={step(x,i) for x in P for i in range(n)}
    cuts={step(x,n-1) for x in P}
    assert len(U)==len(P)*n and all(any(step(x,i) in cuts for i in range(n)) for x in A)
    return len(P)
def agreed(Z):
    law=Z['range'];T=law['table']
    H={a:R['IT'][a]['h'] for a in T};counts=Counter(H.values())
    def weight(a):return 1/(F(len(counts))*counts[H[a]])
    for i in [0,-1]:
        assert F(law['fixed'][i])==sum(weight(a)*F(v[i]) for a,v in T.items())
    for i,tag in enumerate(['lo','hi']):
        value,choices=law[tag]
        assert F(value)==sum(weight(a)*F(v[sum(choices[step(a,b)]<<(3-b) for b in range(4))]) for a,v in T.items())
        assert F(law['independent'][0])<=F(value)<=F(law['independent'][1])
def stage(k):
    G=read('gate'+k);Z=read('out'+k)
    assert (D/('measure'+k+'.start')).is_file() and (D/(k+'.md')).read_text(encoding='utf8')==table(k)
    for w in W:
        z=Z[w]
        M=R[w];A=[x[0] for x in z['choices']] if k=='A' else z['windows']
        verify(k,[M[a]['h'] for a in A],z,199)
        if k=='A':
            O=read('supportA')['details'][w]['stats']
            assert pack(A,2)==O['all all full'][0][5]
            for a,i,j,d,e,f in z['choices']:
                assert M[a]['L'][i]==M[a]['L'][j] and abs(d-e)<=f
            assert abs(z['groups']['all'][2]-z['value'])<1e-12
        else:
            assert pack(A,4)==read('support'+k)['summary'][w][5]
            assert sum(z['groups']['all'][-3:])==len(A)
            assert abs(z['groups']['all'][2]-z['value'])<1e-12
            if k=='C':
                assert all(sum(c.values())==len(A) for c in z['shifts'])
    if k!='A':agreed(Z)
    for i in range(20):
        for arm,T in read(k+str(i)).items():
            for w in W:verify(k,None,T[w],39)
    passed=G['passed'] and all(Z[w]['ok'] for w in W)
    assert not passed
    print(k,'controlled',G['passed'],'qualified',passed)
if __name__=='__main__':
    safe();guard('scope','intake');R=read('roster')
    for k in 'ABC':stage(k)
