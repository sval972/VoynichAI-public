"""Small historical-format fixtures testing alternatives and division labels."""
from xml.etree import ElementTree as ET
from fr24432_words import corpus, calculate


def controls():
    xml = """<body><pb n="1r"/><handShift scribeRef="#SH1"/>
    <div type="text" xml:id="fit"><p>abc xyz</p></div>
    <div type="text" xml:id="target"><div type="incipit"><p>xyzabc</p></div>
    <p>dog <choice><orig><choice><abbr>a<lb break="no"/>bc</abbr>
    <expan>a<lb break="no"/><ex>q</ex>bc</expan></choice></orig>
    <reg>Z</reg></choice> rat</p><p>dog <choice><abbr>a</abbr><expan>a<ex>q</ex></expan></choice><lb/>bc kit</p>
    <p>foo <unclear>q</unclear><lb/>zz</p><pb n="2r"/><p>ay<lb/>zip</p></div></body>"""
    units=corpus(ET.fromstring(xml))
    assert len(units)==5
    _,_,_,written,exp=units[1]
    assert len(written)==len(exp)==2
    assert written[0].tokens[-1]==("a",True) and written[1].tokens[0]==("bc",True)
    assert exp[1].tokens[0]==("qbc",True) and written[1].before=="no"
    result=calculate(units)["by_work"]["prose/target"]["counts"]
    assert result["split_abbr_hits"]==result["split_abbr_n"]==1
    assert result["complete_abbr_hits"]==result["complete_abbr_n"]==1
    assert result["complete_n"]==2 and result["wrong_n"]==3
    assert result["wrong_hits"]==0
    print("Alternative branches, divided abbreviation, false join, uncertain row and wrong folio controls passed.")


if __name__=="__main__":
    controls()
