from fractions import Fraction
import xml.etree.ElementTree as ET

from tools.bar_transfer_gate import BOOKS,joint,metrics
from tools.menota_bar_transfer import panel
from tools.menota_restoration import marked


def test_mark_keeps_grapheme_names_and_exact_context():
    assert marked(ET.fromstring("<facs>«drot»a<am>«bar»</am>r</facs>"),"am")==(
        ("«drot»","a"),("«bar»",),("r",))
    assert marked(ET.fromstring("<facs>a<am>«bar»<unclear>o</unclear></am>r</facs>"),"am") is None
    assert marked(ET.fromstring("<facs><am>«bar»</am></facs>"),"am") is None


def test_novel_frame_rule_and_context_support_boundary():
    fit={((str(i),"u"),()):(1,("m",)) for i in range(5)}
    fit.update({((str(i),"a"),()):(3,("n",)) for i in range(8)})
    cases={(("x","u"),()):(2,None),(("y","e"),()):(2,None),next(iter(fit)):(4,None)}
    rows=panel(fit,cases)
    assert len(rows)==2
    assert [(a,b) for _,_,_,a,b in rows]==[(("m",),("n",)),(("n",),("n",))]


def test_foil_preserves_boundary_and_missing_calls():
    rows=[dict(pos=p,truth=y,local=a,baseline=b) for p,y,a,b in
          [("internal","x","x","x"),("internal","y","y","x"),("terminal",None,"z","z")]]
    assert metrics(rows)==(Fraction(2,3),Fraction(1,3),Fraction(1,3),Fraction(1,3),
                           Fraction(1,3),Fraction(1,3))


def test_joint_decision_mixed_outcomes():
    for outcomes,expected in [(("support","support"),"support"),
                              (("unassessable","clear_failure"),"clear_failure"),
                              (("unassessable","support"),"unassessable"),
                              (("support","inconclusive"),"inconclusive")]:
        assert joint({b:{"decision":v} for b,v in zip(BOOKS,outcomes)})==expected
