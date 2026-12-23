from collections import Counter
from src.statistics import bag_reading_code as study


def test_reciprocal_anchors_with_duplicated_words_and_ties():
    x=[Counter(bag) for bag in ["aaab","ba","bbbb"]]
    y=[Counter(bag) for bag in ["yyyx","xy","xxxx"]]
    for audit in (False,True):
        assert study.infer(x,y,["a","b"],["x","y"],audit)=={"a":"y","b":"x"}
        assert study.infer(x,[Counter(x=1,y=1)]*3,["a","b"],["x","y"],audit)=={}


def test_document_scrambles_preserve_mass_and_hide_word_order():
    keys=[(str(i),str(i)+"r",str(j)) for i in range(4) for j in range(2)]
    x={k:["A","C"] if k[-1]=="1" else ["C"] for k in keys}
    y={k:["xx","e"] if k[-1]=="1" else ["e"] for k in keys}
    doc,log=study.documents(keys,x,y)
    other,_=study.documents(keys,x,{k:w[::-1] for k,w in y.items()})
    assert doc==other
    assert doc["LINE"]!=doc["WRONG_LINE"] and log["singleton_pages"]==0


def test_locked_code_fails_on_hidden_groups():
    from random import Random
    rnd=Random(29)
    groups={str(g):[["p","k",str(j),"yes","yes","yes","no","yes","no","no"]
                    for j in rnd.sample(range(10000),12)] for g in range(10)}
    result=study.evaluate(groups,0)
    assert all(p["decision"]=="CORRESPONDENCE_GAIN" for p in result["panels"].values())
