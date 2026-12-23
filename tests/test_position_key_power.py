from itertools import combinations,product
from src.statistics import position_key_power as study
from src.statistics.hidden_word_context import one_edit


def test_equal_width_and_separated_width_eligibility_invariant():
    for n in (2,3):
        words=["".join(s) for s in product("ab",repeat=n)]
        for key in product((False,True),repeat=n):
            def code(w):
                return "".join(("b" if c=="a" else "a") if flip else c for c,flip in zip(w,key))
            for x,y in combinations(words,2):
                assert one_edit(x,y)==one_edit(code(x),code(y))
    assert not one_edit("aa","aaaa")
    assert one_edit("aa","aaa") and not one_edit("aa","bbb")


def test_token_order_barriers_dropped_initial_and_layout_extent():
    tokens=[study.Token(w,0,j) for j,w in enumerate(("remove","prex","staa","prey","stab"),1)]
    tokens+=[study.Token("prex",1,1),study.Token("staa",1,3)]
    rows,end=study.place(tokens,0,[("g","r","r.1",3),("g","r","r.2",2)])
    assert end==7 and len(rows["g"])==2
    assert all(e.line==("r","r.1") for e in rows["g"])
    starts=study.locations(50,6)
    assert len(starts)==8 and all(a+6<=b for a,b in zip(starts,starts[1:]))


def test_same_word_body_partition_under_distinct_position_keys():
    edges=[study.reader.Edge("a","cuex",w,True,"","",(),(),False) for w in ("stema","stemb","other")]
    enc,reverse=study.encoding({"g":edges})
    assert enc["g"][0].word[:-1]==enc["g"][1].word[:-1]
    assert reverse[enc["g"][0].word[:-1]]=="stem" and len(reverse)==2


def test_sensitivity_includes_unsupported_panels_in_denominator():
    good={"status":"ENDING_ASSIGNMENT_RECOVERED"}
    partial={"status":"INSUFFICIENT_SUPPORT"}
    result=study.decision(good,{"status":"UNRESOLVED"},[good]*8+[partial]*4)
    assert result["status"]=="MIXED_LATIN_DETECTION"
