from collections import Counter
from itertools import product
from src.statistics import annotated_dictionary as model


def token(i,word,lemma):
    return i,word,lemma,"NOUN",frozenset()


def test_homographs_and_unicode_no_case_or_script_change():
    tokens=[token(1,"þa","A"),token(2,"þa","B"),token(3,"þas","A"),token(4,"Þa","A")]
    assert model.labeled_edges(tokens,False)==model.labeled_edges(tokens,True)==[["þa","þas",1,1]]


def test_balanced_weight_can_reverse_count_majority():
    pos=Counter({("a","aa"):3,("c","cc"):1})
    neg=Counter({("a","aa"):4,("d","dd"):16})
    result,accepted,mapping=model.fit(pos,neg,False)
    assert ("a","aa") in accepted and model.predict_dictionary(("a","aa"),mapping)
    assert result["constructed"]["tp"]==4 and result["constructed"]["fp"]==4
    assert result["price_lower"]==result["price_upper"]==0


def test_conflicting_chains_against_exhaustive_labeled_dictionary():
    edges=[("a","aa"),("aa","aaa"),("aaa","aaaa")]
    pos=Counter(dict(zip(edges,[5,3,2])))
    neg=Counter({edges[0]:1,("b","bb"):8})
    for audit in [False,True]:
        r,_,_=model.fit(pos,neg,audit)
        scores=[]
        for m in product(*(range(i,i+3) for i in range(4)),range(3),range(1,4)):
            # The b chain is disjoint. Only within-chain canonical indices enter an edge.
            use={e for i,e in enumerate(edges) if m[i]==m[i+1]}
            if m[-2]==m[-1]:use.add(("b","bb"))
            scores.append(model.confusion(pos,neg,use.__contains__)["balanced_numerator"])
        assert r["constructed"]["balanced_numerator"]==max(scores)
        assert r["unrestricted"]["balanced_numerator"]-max(scores)==r["price_lower"]==r["price_upper"]


def test_zero_gain_tie_and_unseen_forms():
    pos=Counter({("a","aa"):3})
    neg=Counter({("a","aa"):3})
    r,gains,mapping=model.fit(pos,neg,False)
    assert not gains and not mapping and r["constructed"]["tp"]==0
    assert r["positive_only"]["tp"]==r["positive_only"]["fp"]==3
    assert not model.predict_dictionary(("z","zz"),mapping)


def test_precision_of_both_thresholds_and_open_result():
    c=dict(price_lower=5,price_upper=5,price_denominator=100,positive_loss_lower=10,positive_loss_upper=10,positive=100)
    assert model.decide([c])==("CONSISTENCY_COST_AT_MOST_FIVE_POINTS","NINETY_PERCENT_SENSITIVITY_CONSTRUCTIBLE")
    c.update(price_upper=6,positive_loss_upper=11)
    assert model.decide([c])==("UNRESOLVED_CONSISTENCY_COST","UNRESOLVED_NINETY_PERCENT_SENSITIVITY")


def test_refuse_without_both_label_classes():
    rows=[dict(ordinal=0,block=0,source_id="s",dispositions=[],edges=[["a","aa",1,0]])]
    result=model.evaluate(rows,False,lambda x:None)
    assert result["outcome"]=="INSUFFICIENT_ANNOTATED_GRAPH_SUPPORT" and "full" not in result
