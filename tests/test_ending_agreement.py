from collections import Counter,defaultdict
import pytest
from src.statistics import ending_agreement as e


def edge(line,x,y,lemma="stem",linked=True,case="Nom"):
    feature=(case,"Sing")
    return e.Edge(line,"pre"+x,"stem"+y,True,lemma,"NOUN",feature,feature,linked)


def test_excluded_stem_and_complementary_probabilities():
    c=(4,5,True)
    fit=defaultdict(Counter),defaultdict(lambda:defaultdict(Counter))
    for stem,xy,n in [("stem",("x","a"),10000),("xxxx",("x","b"),5),("rrrr",("y","a"),7)]:
        fit[0][c][xy]+=n
        fit[1][c][stem][xy]+=n
    prob=e.model(fit,True)
    actual=prob(c,"stem","x","y","a","b")
    assert actual==pytest.approx(.25+.5/(1+11*15))
    assert 1-actual==pytest.approx(prob(c,"stem","x","y","b","a"))


def test_eligible_links_after_same_sentence_and_markup_barriers():
    raw=("# sent_id = s1\n1\tinit\tinit\tX\t_\t_\t0\troot\t_\t_\n"
         "2\tadjx\tadj\tADJ\t_\tCase=Nom|Number=Sing\t3\tamod\t_\t_\n"
         "3\tnamo\tnam\tNOUN\t_\tCase=Nom|Number=Sing\t1\tdep\t_\t_\n"
         "4\t.\t.\tPUNCT\t_\t_\t1\tpunct\t_\t_\n"
         "5\tother\tother\tX\t_\t_\t1\tdep\t_\t_\n\n").encode()
    blocks,log=e.project(raw,"owned")
    assert len(blocks[0])==1 and blocks[0][0].linked
    assert blocks[0][0].right_features==("Nom","Sing") and log["counts"]["barrier"]==1
    assert not e.grammar({"Case=Nom,Acc","Number=Plur"})


def test_annotations_only_filter_after_surface_choice():
    a,b=edge("l1","x","a"),edge("l2","y","b",case="Acc")
    forecast=lambda *args:.7
    r=e.block_result([a,b],forecast)
    assert r["ALL"]==r["DISJOINT"]==r["LINKED_DISJOINT"]
    assert not r["SAME_CASE_NUMBER"]
    assert e.block_result([a,b._replace(line=a.line)],forecast)["ALL"]=={}
    changed=e.block_result([a,b._replace(linked=False,lemma="different")],forecast)
    assert changed["ALL"]==r["ALL"] and not changed["LINKED_AGREEMENT"]


def test_no_training_from_held_fold():
    a,b=edge("l1","x","a"),edge("l2","y","b")
    total,stems=e.fitting({0:[a],1:[b],5:[a]},0)
    assert sum(total[e.cell(a)].values())==1 and total[e.cell(a)][("y","b")]==1
