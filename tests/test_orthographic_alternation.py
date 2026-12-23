from itertools import product
from src.statistics.orthographic_alternation import learn, learn_joins, join, record, evaluate


def test_optimum_against_explicit_class_assignments():
    words=[(1,2,1,3),(2,2,4),(3,4,1),(3,2,1)]
    classes,score=learn(words,True)
    assert score==max(sum(t[a-1]!=t[b-1] for w in words for a,b in zip(w,w[1:]))
                      for t in product((0,1),repeat=4))
    assert len(classes)==4


def test_pair_collapse_demands_bidirectional_exclusivity_and_distinct_types():
    words=[(30,31,i) for i in range(12)]
    pairs=learn_joins(words)
    assert (30,31) in pairs and len(join(words[0],pairs))==2
    assert (30,31) not in learn_joins(words+[(31,)])
    assert not learn_joins([words[0]]*100)


def test_word_position_alone_contributes_zero_excess_and_seen_words_excluded():
    fit=[(1,2),(3,4),(1,4),(3,2)]*8
    held=[(1,2),(1,4,1),(1,2,3),(3,2,1),(3,4,3)]*8
    r=evaluate(fit,held,False,False,True)
    assert r['held_tokens']==32 and abs(r['score'])<1e-12
    assert record('aeiou',True,True)==()
