"""Source/parser and sham checks on invented TEI. No historical outcomes."""
import random
from collections import Counter
from xml.etree.ElementTree import fromstring
from tools.abbr_direction_custody import fake_word, form, fontenay_part, french_unit


def read(xml):
    return [None if p is None else tuple(form(p,i) for i in (0,1))
            for p in french_unit(fromstring(xml))]


def run():
    assert fontenay_part(fromstring("<w>p<choice><expan>er</expan><abbr>̄</abbr></choice>a</w>")) == [
        ("p","p"),("̄","er"),("a","a")]
    assert fontenay_part(fromstring("<w>a<lb/>b</w>")) is None
    assert fontenay_part(fromstring("<w>x<unclear>a</unclear></w>")) is None
    assert read("<p>aa bb<lb break='no'/>cc dd</p>") == [
        ("aa","aa"),None,None,None,("dd","dd")]
    assert read("<p>aa, bb. cc;dd ee</p>") == [
        ("aa","aa"),None,("bb","bb"),None,None,("ee","ee")]
    assert read("<p>a<choice><abbr>̄</abbr><expan><ex>mm</ex></expan></choice>b</p>")==[("āb","ammb")]
    assert read("<p>aa b<unclear>z</unclear>c dd</p>") == [
        ("aa","aa"),None,None,None,("dd","dd")]
    assert read("<l><choice><orig>ſol</orig><reg>sol</reg></choice> aa</l>") == [
        ("ſol","ſol"),("aa","aa")]
    rnd=random.Random(17)
    counts=Counter()
    p=[("q","q"),("̄","ua"),("k","k")]
    result=fake_word(p,sorted("abcd"),rnd,counts)
    assert len(result)==3 and result[0]=="q" and result[-1]=="k"
    assert result[1] in "abcd" and counts["changed_target"]==1
    assert fake_word([("xy","xy")],[],rnd,counts)=="xy"
    print("9 synthetic custody assertions passed")


if __name__=="__main__":
    run()
