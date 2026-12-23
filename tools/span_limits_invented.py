"""Published totals and invented sets only. No observation, identifier or certificate inputs."""
from itertools import combinations,product
from pathlib import Path
import json

K=(20,22,24,26,30)
SAMPLES=(20,22,24,25,26,30,32)
PERCENT=(0,1,5,10)
VIEWS=('IT','ZL')
PANEL=('ALL','EQUAL','UNEQUAL')
# eligible, zero edit, positive extra, source cuts, forced hits
E2307={'IT':[(638,347,27,4153,4110),(259,81,None,1907,1725)],
       'ZL':[(323,171,5,1918,1907),(110,44,None,801,709)]}
DATA=json.loads((Path(__file__).resolve().parents[1]/'reports'/'SHARED_PARITY_COUNTS.json').read_bytes())


def info(v,p):
    return DATA[v+'_EVA '+p]


def floor(v,p,k,j):
    cell=info(v,p)[3][SAMPLES.index(k)][j]
    if p=='ALL':
        return max(cell,sum(floor(v,q,k,j) for q in PANEL[1:]))
    return cell


def guaranteed(n,f,s):
    assert 0<=s<=n and 0<=f<=n
    return max(0,s+f-n)


def overlap():
    for v in VIEWS:
        n,e,u=(info(v,p)[0] for p in PANEL)
        assert n==e+u
        E,U=E2307[v]
        agreed=E[0]-E[2]
        for p in PANEL:
            N=info(v,p)[0]
            for j in (0,1):
                F=[floor(v,p,k,j) for k in K]
                print(v,p,j,'threshold',[N-f+1 if f else None for f in F])
                if p=='EQUAL':
                    for label,size in [('compatible',agreed),('triple style',459)]:
                        print(label,[guaranteed(N,f,size) for f in F])
                elif p=='UNEQUAL':
                    print('eligible',[guaranteed(N,f,U[0]) for f in F])
                else:
                    print('triple',[guaranteed(N,f,646) for f in F])
        assert all(guaranteed(N,floor(v,p,k,j),z)==0
            for N,p,z in [(e,'EQUAL',E[1]),(u,'UNEQUAL',U[1]),(n,'ALL',U[1]+E[1])]
            for j in (0,1) for k in K)
        print('zero & compatible',guaranteed(E[0],E[1],agreed),min(E[1],agreed))
        print('eligible all cuts forced lower by counting',*(r[0]-r[3]+r[4] for r in (E,U)))


def small():
    for n in range(8):
        for s,f in product(range(n+1),repeat=2):
            outcomes=[len(set(x)&set(range(s))) for m in range(f,n+1) for x in combinations(range(n),m)]
            assert (min(outcomes),max(outcomes))==(guaranteed(n,f,s),s)
    # All matched internal cuts under deletion of a silent leading symbol.
    def render(ws):
        return [w.replace('z','') for w in ws]
    a,b=['a','zbc','de'],['az','bc','de']
    assert ''.join(a)==''.join(b) and a[1:]!=b[1:] and render(a[1:])==b[1:]
    # Same retained span, different field counts. One missing cut, two forced.
    c,d=['ab','c','d'],['a','b','c','d']
    assert ''.join(c)==''.join(d) and len(c)!=len(d)
    # Same counts and exact joined text but shifted cut.
    assert ''.join(['a','bc'])==''.join(['ab','c'])
    print('adversarial counts and renderings checked')


if __name__=='__main__':
    small()
    overlap()
