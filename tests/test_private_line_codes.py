from itertools import permutations,product
from src.statistics import private_line_codes as study
from src.statistics.position_key_power import Token


def line(words):
    return (len(words),study.mask(words),study.mask(words))


def test_matching_with_competing_lines_has_an_unavoidable_loss():
    source=list(map(line,['aab','ccd','efg']))
    target=list(map(line,['xxy','xyz','pqr']))
    result,proof=study.compare(source,target,True,True)
    assert result['MERGE']==1 and len(proof['MERGE'])==2


def test_mergers_and_source_boundary_restarts_are_distinct():
    source=[(3,study.mask('aba'),0)]
    assert study.compare(source,[line('xxx')],True,False)[0]=={'BIJECTIVE':1,'MERGE':0,'RESTART_MERGE':0}
    assert study.compare(source,[line('xyz')],True,False)[0]=={'BIJECTIVE':1,'MERGE':1,'RESTART_MERGE':0}


def test_capacity_agrees_with_bijections_by_enumeration():
    for left in product(['abc','aba','aab'],repeat=3):
        for target in [('ppq','ppp','xyz'),('abc','abc','abc')]:
            s=list(map(line,left))
            t=list(map(line,target))
            actual,_=study.compare(s,t,True,False)
            best=max(sum(all(a[i]!=a[j] or b[i]==b[j] for i in range(3) for j in range(i)) for a,b in zip(left,p)) for p in permutations(target))
            assert actual['MERGE']==3-best


def test_barrier_inside_line_relaxes_equalities_only_across_it():
    stream=[Token(w,s,i) for w,s,i in [('q',0,1),('a',0,2),('a',0,3),('a',0,5),('a',1,1)]]
    assert study.sample(stream,0,[('k',4)])==[(4,study.mask('aaaa'),study.mask('aabc'))]
