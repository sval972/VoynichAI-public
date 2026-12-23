from itertools import product
from src.statistics import native_phase_cycles as study


def test_integer_period_characterization_against_exhaustive_phases():
    graphs=[[(0,2,0),(1,2,1),(1,3,2),(0,3,d)] for d in range(5)]
    for edges in graphs:
        cycles,_=study.forest(edges,list(range(len(edges))))
        d=study.independent_gcd(edges)
        for k in range(2,6):
            ok=any(all((a[v]-a[u]-pos)%k==0 for u,v,pos in edges) for a in product(range(k),repeat=4))
            assert (d%k==0)==ok==all(n%k==0 for n,path in cycles)


def test_multiple_cycle_gcd_one_and_disjoint_certificates():
    edges=[(0,1,0),(0,1,2),(2,3,0),(2,3,3),(4,5,0),(4,5,1)]
    certs,d=study.pack(edges,0)
    assert d==1 and len(certs)==2
    assert all(study.independent_gcd([edges[i] for i in ids])==1 for ids in certs)
    assert not set(certs[0])&set(certs[1])


def test_unique_filter_checks_every_witness_before_building_tuple():
    records=[(("g","p","1"),[["a","a","z"],["b","c","z"]])]
    edges,occ=study.graph(records,True)
    assert len(edges)==1 and occ[0][-2:]==[2,["z","z"]]


def test_two_phase_upper_against_exact_necessary_exceptions():
    edges=[(0,2,0),(1,2,1),(1,3,2),(0,3,0)]
    errors,a=study.two_phases(edges)
    best=min(sum((q[v]-q[u]-d)%2 for u,v,d in edges) for q in product(range(2),repeat=4))
    assert 0<len(study.pack(edges,0)[0])<=best<=len(errors)
