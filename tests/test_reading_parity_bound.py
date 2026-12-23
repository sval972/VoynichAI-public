from itertools import product
from random import Random

from src.statistics.reading_parity_bound import bound, column_rank, evaluate, parity, rank


def test_rank_and_exact_minimum():
    rng = Random(12)
    for _ in range(50):
        rows = [(j, rng.randrange(4)*2+1, rng.randrange(4)) for j in range(10)]
        assert rank([x for _,x,y in rows]) == column_rank([x for _,x,y in rows])
        best = min(sum((c ^ (a if x & 2 else 0) ^ (b if x & 4 else 0)) != y for _,x,y in rows)
                   for a,b,c in product(range(4),repeat=3))
        assert bound(rows, True)["floor"] <= best


def test_spaces_erasure_permutations_and_fixed_offset():
    assert parity(["AB","BA"], "AB") == parity(["B","ABA"], "AB", True) == 0
    rows = [(i, (i%4)*2+1, 5 ^ (3 if i%4&1 else 0)) for i in range(30)]
    assert bound(rows, True)["floor"] == 0


def test_specificity_for_group_codes_and_sensitivity_for_line_variation():
    books = {"FG_FSG": {}, "EVA": {}}
    for g in range(12):
        for i in range(30):
            key = (str(g),str(g)+"r",str(i))
            books["FG_FSG"][key] = ["A","A"]
            books["EVA"][key] = [["a","b"],["z"]][g%2]
    fixed, _ = evaluate(books,"EVA",True)
    assert fixed["ALL"]["local_floor"] == 0 < fixed["ALL"]["pooled_floor"]
    for (g,p,i) in books["EVA"]:
        books["EVA"][g,p,i] = [chr(97+int(i)%8)]
    changing, _ = evaluate(books,"EVA",True)
    assert changing["ALL"]["decision"] == "LOCAL_FLOOR"
