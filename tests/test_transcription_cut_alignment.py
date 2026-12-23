from itertools import product
from src.statistics import transcription_cut_alignment as study


def enumerate_tiny(a,b):
    paths=[]
    def go(i,j,cost,path):
        if i==len(a) and j==len(b):
            paths.append((cost,path))
            return
        if i<len(a): go(i+1,j,cost+1,path+[(i+1,j)])
        if j<len(b): go(i,j+1,cost+1,path+[(i,j+1)])
        if i<len(a) and j<len(b): go(i+1,j+1,cost+(a[i]!=b[j]),path+[(i+1,j+1)])
    go(0,0,0,[(0,0)])
    best=min(cost for cost,path in paths)
    return best,[{y for cost,path in paths if cost==best for x,y in path if x==i} for i in range(len(a)+1)]


def test_all_optimal_vertices_and_width_only_projection():
    for a,b in product(('','a','aa','ab','ba'),repeat=2):
        expected=enumerate_tiny(a,b)
        assert study.possible(a,b,True)==study.possible(a,b,False)==expected
        _,width=enumerate_tiny('a'*len(a),'a'*len(b))
        assert width==[study.width_positions(i,len(a),len(b)) for i in range(len(a)+1)]


def test_same_count_can_require_more_edits_at_the_supplied_ranks():
    r=study.line(['ab','c'],['a','bc'],False)
    assert r['extra']==2 and r['apart']==1 and r['cost']==0


def test_different_counts_and_ambiguous_repeated_characters():
    r=study.line(['a','a'],['a','a','a'],True)
    assert r['forced']==1 and r['ranks'][0][2]==[1,2]
    assert study.classify({1,2},{2})=='ambiguous'
