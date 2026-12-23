import unittest
from src.statistics.component_cut_necessity import ComponentCutNecessity as C

class CutTests(unittest.TestCase):
    def test_mandatory(self):r=C({'ab':['x']}).analyze(['a','b']);self.assertEqual(r['cut_roles'][0]['role'],'MANDATORY_CROSSING')
    def test_optional(self):r=C({'a':['x'],'b':['y'],'ab':['z']}).analyze(['a','b']);self.assertEqual((r['total_labelled_paths'],r['cut_roles'][0]['role']),(2,'OPTIONAL_CROSSING'))
    def test_never(self):self.assertEqual(C({'a':['x'],'b':['y']}).analyze(['a','b'])['cut_roles'][0]['role'],'NEVER_CROSSED')
    def test_no_vacuity(self):r=C({'ab':['x']}).analyze(['a','b','c']);self.assertTrue(all(c['role']=='NO_COMPLETE_PATH' for c in r['cut_roles']));self.assertIsNone(r['minimum_crossed_cuts'])
    def test_joint_no_individual_necessity(self):r=C({'a':['x'],'c':['y'],'ab':['z'],'bc':['q']}).analyze(['a','b','c']);self.assertEqual(r['minimum_crossed_cuts'],1);self.assertEqual([c['role'] for c in r['cut_roles']],['OPTIONAL_CROSSING']*2)
    def test_two_cut_edge(self):r=C({'abc':['x']}).analyze(['a','b','c']);self.assertEqual(r['crossing_count_histogram'],{'2':1});self.assertTrue(all(c['crossing_paths']==1 for c in r['cut_roles']))
    def test_labels(self):r=C({'a':['x','y'],'aa':['z']}).analyze(['a','a']);self.assertEqual(r['crossing_count_histogram'],{'0':4,'1':1})
    def test_duplicate_labels(self):self.assertEqual(C({'ab':['x','x']}).analyze(['a','b'])['total_labelled_paths'],1)
    def test_unicode_codepoints(self):r=C({'αβ':['x']}).analyze(['α','β']);self.assertEqual(r['recorded_word_cuts'],[1])
    def test_no_cut(self):r=C({'a':['x'],'aa':['y']}).analyze(['aa']);self.assertEqual((r['total_labelled_paths'],r['boundary_respecting_paths'],r['cut_roles']),(2,2,[]))
    def test_original_unchanged(self):t=['a','b'];r=C({'ab':['x']}).analyze(t);self.assertEqual(t,r['original_tokens']);self.assertEqual(t,['a','b'])
    def test_token_contract(self):
        for t in ([],[''],['a',''],['a',1],'ab',['a']*65):
            with self.assertRaises(ValueError):C({'a':['x']}).analyze(t)
    def test_text_limit(self):
        with self.assertRaises(ValueError):C({'a':['x']}).analyze(['a'*4097])
    def test_bad_book(self):
        with self.assertRaises(ValueError):C({'':['x']})

if __name__=='__main__':unittest.main()
