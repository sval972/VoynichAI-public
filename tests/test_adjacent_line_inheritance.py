from itertools import combinations, product
from src.statistics.adjacent_line_inheritance import capacities, near, evaluate


def test_all_small_link_graphs():
    for masks in product(range(8), repeat=3):
        def brute(rows):
            for n in range(3, -1, -1):
                for a in combinations(range(len(rows)), n):
                    for b in combinations(range(3), n):
                        if all((rows[i] >> j) & 1 for i,j in zip(a,b)):
                            return n
        c=capacities(list(masks),3,True)
        assert c["forward"]==brute(masks)
        assert c["generous"]==brute((7, *masks))
        assert c["any_generous"]>=c["generous"]


def test_edit_rule():
    for x,y in (("ab","ab"),("abc","ac"),("bc","abc"),("ab","abc"),("ab","ax")):
        assert near(x,y) and near(y,x)
    assert not near("ab","ba") and not near("abcd","ad")


def test_real_loci_only():
    book={("g","p","p."+str(i)):["aaaa","bbbb","cccc","dddd"] for i in (1,2,4,5,8)}
    report,rows=evaluate(book,True,1,31)
    assert report["totals"]["pairs"]==1
    assert rows["g"]["pairs"][0]["donor"]==1
    assert report["fractions"]["edit_forward"]==1
