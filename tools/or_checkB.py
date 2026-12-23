"""Independent direct ordered pairs and exact backward ranges."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from or_coherent import *
import or_B as B
def direct(v):
    a,b,c,d=v;n=len(a)
    def dot(i,j):return int(a[i]==b[j])+int(d[i]==c[j])-int(a[i]==c[j])-int(d[i]==b[j])
    return F((n-1)*sum(dot(i,i) for i in range(n))-sum(dot(i,j) for i in range(n) for j in range(n) if i!=j),2*n*(n-1))
def check(M,Z):
    import or_scope
    for w,R in M.items():
        z=Z[w];J=or_scope.verify(R,'B')
        assert J==cases(R,'B') and list(cases(R,'B'))==z['windows']
        H=[R[a]['h'] for a in z['windows']];verify('B',H,z,199)
        C=Counter(H)
        g=sd('B',-1,w,'real','disrupt')
        originals={t:{j:R[t]['L'][j] for j in R[t]['I']} for t in sorted({s0 for a in J for s0 in window(a)})}
        assert z['movable']==sum(len(u) for u in originals.values() if len(set(u.values()))>1)
        for rep in range(-1,199):
            vals={};diff=0
            for t,u in originals.items():
                v=list(u.values())
                if rep>=0:g.shuffle(v)
                vals[t]=dict(zip(u,v))
                diff+=sum(x!=y for x,y in zip(v,u.values()))
            V=[direct([[vals[t][j] for j in J[a]] for t in window(a)]) for a in z['windows']]
            if rep<0:assert list(map(F,z['scores']))==V
            else:
                assert diff==z['movement'][rep]
                assert sum(v/C[h] for v,h in zip(V,H))/len(C)==F(z['draws'][rep])
    def local(a,I,v):return direct([[M[W[b]][t]['L'][j] for j in I] for t,b in zip(window(a),v)])
    check_range(M,'B',Z['range'],local)
def test():
    fixture_dp()
    for v in itertools.product(itertools.product([3,5],repeat=3),repeat=4):
        assert B.terms4(v)[0]==direct(v)==-direct([v[i] for i in [0,2,1,3]])
if __name__=='__main__':
    safe();test()
    if sys.argv[1]=='audit':
        guard('scope','intake','lockB','preB')
        check(read('roster'),read('outB'));decision('B');save('auditB',{'ok':True})
    else:assert sys.argv[1]=='test'
