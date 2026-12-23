from itertools import permutations

from tools.book_iv_source_pilot import ALLOWED, Passage, grade, index_candidates, lock
from tools.division_junction_opportunity import page_seams


def test_injective_key_and_exception_oracle():
    library = [Passage("w", "one", ["ssfa"]), Passage("w", "two", ["asas"])]
    req = [{"id":"0", "prefix":"aaab"}, {"id":"1", "prefix":"baba"}]
    matches, _ = index_candidates(library, req)
    pred = lock(library, req, matches)
    for q, p in zip(req, pred):
        count = 0
        for source in library:
            possible = []
            for a,b in permutations("asf",2):
                mapping = {"a":a,"b":b}
                possible.append(all(mapping[x] in ALLOWED[y] for x,y in zip(q["prefix"],source.body,strict=True)))
            count += any(possible)
        assert count == p["methods"]["printed"]["count"] == 1
    assert pred[0]["methods"]["literal"]["count"] == 0
    assert "a" not in pred[0]["methods"]["printed"]["key"]


def test_common_address_and_no_future_credit():
    sources = [Passage("ed1","PS1",["aax"]),Passage("ed2","PS1",["aay"])]
    req = [{"id":"one","prefix":"zz"}]
    idx,_ = index_candidates(sources,req)
    answer=lock(sources,req,idx)[0]["methods"]["printed"]
    assert answer=={"count":2,"call":"shared_address","address":"PS1"}
    sources[1].address="other"
    idx,_=index_candidates(sources,req)
    assert lock(sources,req,idx)[0]["methods"]["printed"]["call"]=="abstain"


def test_source_forecast_and_independent_key_coverage_are_distinct():
    sources=[Passage("ed","A",["aae","ac"])]
    req=[{"id":"one","prefix":"xxy"}]
    idx,_=index_candidates(sources,req)
    pred=lock(sources,req,idx)
    g=dict(id="one",family="example",witness="ed",address="A",offset=0,
           next_signs="xz",truth="ac",complete_word_spans=[[0,2]])
    score=grade(pred,[g])["printed/example"]
    assert score["correct_exact_witness_offset"]==1 and score["source_forecast_correct"]==2
    assert score["correct_mapping"]==1 and not score["verified_whole_words"]


def test_no_seam_through_paragraph_gap_or_intervening_nonprose():
    def row(i, **kw):
        info=dict(kind="P0",width=4,first=2,last=2,opening=("o","l"),terminal="sh",
                  begins=False,ends=False,skip=False,num=i,order=i)
        return info|kw
    sample=[row(1),row(2),row(3,begins=True),row(4,kind="L0"),row(5),row(7)]
    seams=list(page_seams(sample))
    assert len(seams)==1 and seams[0][0]==2 and seams[0][2]=="sh"
