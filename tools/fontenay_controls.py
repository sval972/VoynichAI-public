"""Check graphic-word selection, where divisions go, and within-stint pairing."""
from xml.etree import ElementTree as ET
from fontenay_opportunities import admission

def test():
    short='<w xml:id="w3">d<choice><expan>omi</expan><abbr>̃</abbr></choice>ni</w>'
    full='<w xml:id="w1">domini</w>'
    def line(body):
        return '<lb/><w xml:id="a">a</w>'+body+'<w xml:id="z">z</w>'
    def book(content):
        return ET.fromstring('<TEI><text><body><pb facs="toy.tif"/>'+content+'</body></text></TEI>')
    toy=book(line(full)+line(short)+line(full.replace("w1","w2")))
    _,rec,pairs=admission(toy)
    assert rec["mixed"]==1 and rec["pair_roles"]=={"interior":2}
    assert rec["additional_support"]["nearby_both_penultimate"]==2
    _,rec,_=admission(book(line(full)+'<handShift/>'+line(short)))
    assert rec["mixed"]==0
    _,rec,_=admission(book(line(full)+line(short.replace("ni</w>","<lb/>ni</w>"))))
    assert rec["mixed"]==0 and rec["split"]==1 and rec["lines"]==3
    _,rec,_=admission(book(line(full)+line(short)))
    assert rec["mixed"]==1 and not rec["pair_roles"]
    print("Synthetic whole-word, third-width, line division and hand-shift controls passed.")

if __name__=="__main__":
    test()
