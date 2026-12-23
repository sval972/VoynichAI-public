from itertools import product
import random
from src.statistics.additive_caption_keys import best_keys, lower_bound, make_rows, recode


def brute(rows, cap):
    abc = sorted({c for _,_,w in rows for c in w})
    def loss(weights):
        retained = set()
        for p,_,w in rows:
            score = sum(weights[c] for c in w)
            if 1<=score<=cap:
                retained.add((p,score))
        return len(rows)-len(retained)
    return min(loss(dict(zip(abc,a))) for a in product(range(cap+1),repeat=len(abc)))


def test_floors_against_every_key():
    rng = random.Random(2339)
    for alphabet in ("abc","abcd"):
        for _ in range(12):
            rows = [(p,i,"".join(rng.choices(alphabet,k=rng.randint(1,4))))
                    for p in ("f71r","f72v1") for i in range(7)]
            exact = brute(rows,4)
            floor, evidence = lower_bound(rows,4,False)
            assert (floor,evidence) == lower_bound(rows,4,True)
            assert floor["all"] <= exact <= best_keys(rows,4,33)[0]["misses"]
            if alphabet=="abc":
                assert floor["all"]==exact


def test_true_numerals_and_anagrams():
    rows = [("f71r",i,"x"*i) for i in range(1,16)]
    assert best_keys(rows,30,2339)[0]["misses"]==0
    assert lower_bound(rows,30,False)[0]["all"]==0
    collision = [("f72r1",i,w) for i,w in enumerate(["ab","ba","ab","b"])]
    assert lower_bound(collision,30,True)[0]["all"]==2
    assert best_keys(collision,30,2339)[0]["misses"]==2


def test_panel_substitution_preserves_anagrams_and_word_lengths():
    rows = make_rows({"f71r":[("1",["abc"]),("2",["cba"]),("3",["a","b"])],
                      "f72v1":[("1",["ab"])]})
    transformed = recode(rows,2)
    assert [r[:2] for r in transformed]==[r[:2] for r in rows]
    assert [len(r[2]) for r in transformed]==[3,3,2]
    assert sorted(transformed[0][2])==sorted(transformed[1][2])
