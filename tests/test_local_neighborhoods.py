import unittest
from src.corpus.local_neighborhoods import compare_neighborhoods as f
from tools.E670_inputs import toy
class Tests(unittest.TestCase):
    def test_exact(self):self.assertEqual(f(toy('abc'),toy('abc'))[0]['status'],'RECIPROCAL_UNIQUE_NEIGHBORHOOD_MATCH')
    def test_missing(self):self.assertEqual(f(toy('abc'),None)[0]['status'],'OTHER_LOCUS_MISSING')
    def test_metadata(self):self.assertEqual(f(toy('abc'),toy('abc',page='f1v'))[0]['status'],'METADATA_MISMATCH')
    def test_key_absent(self):self.assertEqual(f(toy('abc'),toy('abd'))[0]['status'],'KEY_NOT_FOUND')
    def test_self_duplicate(self):self.assertEqual(f(toy('abcabc'),toy('abc'))[0]['status'],'SELF_AMBIGUOUS')
    def test_other_duplicate(self):self.assertEqual(f(toy('abc'),toy('abcabc'))[0]['status'],'OTHER_AMBIGUOUS')
    def test_both_duplicate(self):self.assertEqual(f(toy('abcabc'),toy('abcabc'))[0]['status'],'BOTH_AMBIGUOUS')
    def test_source_ineligible(self):self.assertEqual(f(toy('abc',[True,False,True]),toy('abc')),[])
    def test_other_ineligible(self):self.assertEqual(f(toy('abc'),toy('abc',[False,True,True]))[0]['status'],'OTHER_WINDOW_INELIGIBLE')
    def test_shifted_index(self):self.assertEqual(f(toy('abc'),toy('xabc'))[0]['other_center_index'],2)
    def test_protected(self):
        with self.assertRaises(ValueError):f(toy('abc'),toy('abc',split='validation'))
    def test_center_alone_insufficient(self):self.assertEqual(f(toy('abc'),toy('xby'))[0]['status'],'KEY_NOT_FOUND')
    def test_reciprocal(self):
        a=toy('abcd');b=toy('xabcd');forward=f(a,b);back=f(b,a)
        for r in forward:self.assertTrue(any(x['center_index']==r['other_center_index'] and x['other_center_index']==r['center_index'] for x in back))
    def test_unqualified_duplicate_blocks(self):self.assertEqual(f(toy('abc'),toy('abcabc',[True,True,True,False,False,False]))[0]['status'],'OTHER_AMBIGUOUS')
if __name__=='__main__':unittest.main()
