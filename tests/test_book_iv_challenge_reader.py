from itertools import permutations
from tools.book_iv_challenge_reader import acceptance, fixed_prefix, free_prefix
from tools.book_iv_source_pilot import Passage, ALPHABET, ALLOWED


def test_absent_source_shared_substring_and_exception():
    catalog=[Passage("GEN","wrong",["at","sca"])]
    r=fixed_prefix(catalog, "at", dict(zip(ALPHABET,ALPHABET)), 3)
    assert r["address"]=="wrong" and acceptance(r,"sca")==dict(
        accepted=True,independently_readable=[False,True,True],compatible=[True]*3)
    assert not acceptance(r,"saa")["accepted"]
    assert not acceptance(fixed_prefix(catalog,"at",{"a":"a"},3),"sca")["accepted"]


def test_free_reader_counts_boundaries_and_possible_decodings():
    catalog=[Passage("x","one",["fb","a"]), Passage("x","two",["sba"])]
    r=free_prefix(catalog,"xu",1)
    # Independently enumerate all two-letter injections before considering the next sign.
    known=set()
    new=set()
    n=0
    for p in catalog:
        for i in range(len(p.body)-1):
            pairs=[(a,b) for a,b in permutations(ALPHABET,2)
                   if a in ALLOWED[p.body[i]] and b in ALLOWED[p.body[i+1]]]
            n+=bool(pairs)
            for a,b in pairs:
                known.update(c for c in ALPHABET if a in ALLOWED[c])
                new.update(c for c in ALPHABET if set(ALLOWED[c])-{a,b})
    assert n==r["candidates"] and set(r["possible_rows"]["x"])==known
    assert set(r["possible_rows"]["y"])==new and r["address"] is None
    assert r["letters"]==[None]

def test_grade_keeps_wrong_origin_and_exact_continuation_separate():
    from tools.book_iv_challenge_grade import grade
    source=Passage("GEN","a",["at","sca"])
    r=fixed_prefix([source], "at", dict(zip(ALPHABET,ALPHABET)), 3)
    d=acceptance(r,"sca")
    t=dict(kind="absent",in_reference=False,in_fit=False,address="b",book="GEN",witness="LEV",
           offset=0,truth="sca",spans=[[0,3]])
    counts=grade({"b":{"o":r}},{"b":{"o":d}},{"b":{"o":t}})["groups"]["GEN/absent/all"]
    assert counts["false_accepted"]==1 and counts["independently_verified_letters"]==2
    assert counts["correct_address"]==counts["verified_words"]==counts["clean_correct_accepted"]==0
