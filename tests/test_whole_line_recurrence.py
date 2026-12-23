from itertools import product
import random
from src.statistics import whole_line_recurrence as study


def test_index_has_no_false_negatives_under_edits_or_duplicate_grams():
    rng=random.Random(2294)
    words=["a"*20,"aaaaab"*5,"abcde"*6]
    for _ in range(45):
        q="".join(rng.choices("abc",k=23))
        words.extend([q,q[1:],q[:4]+"bb"+q[4:],q[:8]+"cc"+q[10:]])
    rows={i:w for i,w in enumerate(words)}
    for audit in (False,True):
        idx=study.LineIndex(rows,audit)
        for q in words[:18]:
            want={k:d for k,w in rows.items() if (d:=study.edit_distance(q,w))<=3*max(len(q),len(w))//20}
            assert idx.find(q)==want


def test_exact_three_view_recurrence_requires_distinct_leaf_and_all_views():
    keys=[(g,g+"r",k) for g,k in (("a","1"),("a","2"),("b","1"))]
    words=["abcde","fghij","klmno","pqrst"]
    books={v:{k:words for k in keys} for v in ("FG_FSG","ZL_EVA","IT_EVA")}
    assert len(study.census(books,True)["unanimous"])==2
    books["IT_EVA"][keys[-1]]=list(reversed(words))
    out=study.census(books,False)
    assert out["possible_pairs"]==2 and not out["unanimous"]


def test_boundaries_and_minimum_complexity():
    assert study.retained(["ab","cdefg","hijkl","mnopqrst"],"abcdefghijklmnopqrst")
    assert not study.retained(["abcde"]*4,"abcde"*4)
