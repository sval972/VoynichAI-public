from itertools import permutations, product
from tools.kew415_role_solver import accepts,brute,minimum


def test_parser_against_generating_all_paths():
    key={"a":"A","b":"B","s":"ABN","x":"N"}
    groups={a+b+n for a in "as" for b in "bs" for n in ("","s","x")}
    known=groups|{a+b for a in groups for b in groups}
    for n in range(1,6):
        for w in map("".join,product(key,repeat=n)):
            expected=w in known
            assert accepts(w,key,False,False)==expected
            assert accepts(w,key,True)==any("".join(p) in known for p in set(permutations(w)))


def test_global_minimum_with_absent_nulls_overlap_and_bad_rows():
    for words in [("aa","ab","cc","ba"),("abx","abb","cba","cbb"),("a","aa","abbcc","cb")]:
        for caps in [(1,1,0,0,1),(1,0,1,1,0),(0,0,1,0,0)]:
            for order,phase in [(True,True),(False,True),(False,False)]:
                assert minimum(words,caps,order,phase)["minimum"]==brute(words,caps,order,phase)
