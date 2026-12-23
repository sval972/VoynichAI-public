import unittest
from src.statistics.known_word_structure import structure
def row(i,w,units=None,letter=True):return dict(index=i,literal_word=w,units=units or list(w),letter_leading=letter)
class Cases(unittest.TestCase):
    def test_seed_is_fixed(self):
        r=structure([row(0,'xyz'),row(1,'ab'),row(2,'bc'),row(3,'cd'),row(4,'de')],3,'ab')
        self.assertEqual([r['selected_rows'][0]['literal_word'],len(r['selected_rows'])],['ab',4])
    def test_two_unit_refusal(self):self.assertEqual(structure([row(0,'ab'),row(1,'xy')],2,'ab')['selection_status'],'REFUSED')
    def test_longer_bridge_connects(self):
        rows=[row(0,'ab'),row(1,'xy'),row(2,'bcx'),row(3,'yz')]
        self.assertEqual(structure(rows,3,'ab')['selection_status'],'READY')
    def test_earliest_rescan(self):
        r=structure([row(0,'ab'),row(1,'cd'),row(2,'bc'),row(3,'de')],2,'ab')
        self.assertEqual([x['index'] for x in r['selected_rows']],[0,2,1,3])
    def test_duplicate_type_first_only(self):
        r=structure([row(0,'ab'),row(1,'ab'),row(2,'bc')],2,'ab',target_words=2)
        self.assertEqual(len(r['eligible_rows']),2)
    def test_ineligible_punctuation(self):
        r=structure([row(0,'ab'),row(1,'b!c',letter=False)],3,'ab',target_words=2)
        self.assertEqual(r['selection_status'],'REFUSED')
    def test_active_cap_no_substitute(self):
        r=structure([row(0,'ab'),row(1,'bcd'),row(2,'de'),row(3,'ef')],3,'ab',active_cap=5)
        self.assertEqual(r['refusal_reason'],'ACTIVE_INVENTORY_CAP')
    def test_literal_units_not_codepoints(self):
        r=structure([row(0,'áb',['á','b']),row(1,'bc')],2,'áb',target_words=2)
        self.assertIn('á',r['active_units'])
    def test_components_include_repeats(self):
        r=structure([row(0,'aa'),row(1,'bb')],2,'aa',target_words=1)
        self.assertEqual(len(r['components']),2)
    def test_missing_seed_refused(self):
        with self.assertRaises(ValueError):structure([row(0,'ab')],2,'xy')
if __name__=='__main__':unittest.main()
