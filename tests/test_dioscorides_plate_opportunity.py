from xml.etree.ElementTree import fromstring
from tools.dioscorides_plate_opportunity import prose, tokens


def test_chapter_does_not_inherit_neighbor_or_apparatus():
    xml = '<div xmlns="http://www.tei-c.org/ns/1.0"><p>φύλλα <note>ἄνθος</note> ῥίζα</p><div subtype="chapter"><p>καρπός</p></div></div>'
    assert tokens(prose(fromstring(xml))) == ["phulla","riza"]
