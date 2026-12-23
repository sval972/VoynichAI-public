import unittest
from tools.E467_structured_metadata import read_metadata
class StructuredMetadataTests(unittest.TestCase):
    def xml(self,date='<origDate when="1500">ca.1500</origDate>',script='Devanāgarī'):return ('<TEI xmlns="http://www.tei-c.org/ns/1.0"><teiHeader><fileDesc><sourceDesc><msDesc><msIdentifier><institution>Penn</institution><idno>LJS1</idno></msIdentifier><msContents><msItem><incipit>WITHHELD_TEXT</incipit></msItem></msContents><physDesc><scriptDesc><p>'+script+'</p></scriptDesc></physDesc><history><origin>'+date+'</origin></history></msDesc></sourceDesc></fileDesc></teiHeader></TEI>').encode()
    def test_explicit_metadata_ready(self):self.assertTrue(read_metadata(self.xml())['metadata_comparator_ready'])
    def test_range_outside_refused(self):self.assertFalse(read_metadata(self.xml('<origDate notBefore="1500" notAfter="1800">range</origDate>'))['date_ready'])
    def test_foreign_missing_dates_unknown(self):
        for date in ['<origDate calendar="samvat" when="1500">V.S.1500</origDate>','<origDate>date unknown</origDate>']:self.assertFalse(read_metadata(self.xml(date))['date_ready'])
    def test_semantics_omitted_language_not_script(self):
        r=read_metadata(self.xml(script='Sanskrit'));self.assertFalse(r['explicit_script_ready']);self.assertNotIn('WITHHELD_TEXT',str(r));self.assertEqual(r['fields']['scripts'][0]['text'],'Sanskrit')
    def test_dtd_refused(self):
        with self.assertRaises(ValueError):read_metadata(b'<!DOCTYPE x><TEI/>')
if __name__=='__main__':unittest.main()
