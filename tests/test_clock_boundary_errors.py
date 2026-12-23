from itertools import permutations, product
from src.statistics import clock_boundary_errors as study


def records(rows):
    return [(('g','p',str(i)),[r]) for i,r in enumerate(rows)]


def test_one_slip_repairs_many_shifted_positions():
    rows=records([list('abcdef'), list('abxcdef')])
    answer=study.group(rows,True)
    assert answer['lower']==1 and answer['projected']['minimum']==[1,0,0]


def test_multiple_changes_in_a_line_can_be_forced():
    rows=records(list(permutations('abcd')))
    true_cost=[]
    for h in product(range(2), repeat=4):
        changes=[sum(h[ord(w)-97]==h[ord(v)-97] for w,v in zip(r,r[1:])) for _,(r,) in rows]
        true_cost.append([sum(changes),sum(j>1 for j in changes),sum(max(0,j-1) for j in changes)])
    expected=list(map(min,zip(*true_cost)))
    assert expected[1]>0
    for audit in (False,True):
        answer=study.group(rows,audit)
        assert answer['projected']['minimum']==expected
        assert 0<answer['lower']<=expected[0]


def test_original_distances_and_consensus_uniqueness():
    rows=[(('g','p','1'),[list('abcd'),list('xzzq')])]
    answer=study.group(rows,True)
    assert answer['edges']==[(0,1,3)] and answer['n']==3
    assert answer['projected']['minimum']==[0,0,0]
