import copy,unittest
from tools.E355_reference_comparison import compare_word,aggregate
class ReferenceComparison(unittest.TestCase):
    def obs(self,*c,certified=True):return dict(source_candidates=list(c),literal_certified=certified)
    def test_exact(self):self.assertEqual(compare_word('supper',self.obs('supper')),'PASS')
    def test_spelling_not_normalized(self):self.assertEqual(compare_word('super',self.obs('supper')),'FAIL')
    def test_case_not_merged(self):self.assertEqual(compare_word('Oportet',self.obs('oportet')),'FAIL')
    def test_uncertified_match_refuses(self):self.assertEqual(compare_word('lignum',self.obs('lignum',certified=False)),'UNKNOWN')
    def test_uncertified_alternative_refuses(self):self.assertEqual(compare_word('abc',self.obs('abc','abd',certified=False)),'UNKNOWN')
    def test_ambiguous_certification_invalid(self):
        with self.assertRaises(ValueError):compare_word('abc',self.obs('abc','abd'))
    def test_nonmutation(self):
        o=self.obs('supper');saved=copy.deepcopy(o);compare_word('super',o);self.assertEqual(o,saved)
    def test_aggregate_discrepancy_and_unknown(self):
        self.assertEqual(aggregate(['FAIL','UNKNOWN','PASS']),'FAIL');self.assertEqual(aggregate(['PASS','UNKNOWN']),'UNKNOWN');self.assertEqual(aggregate(['PASS','PASS']),'PASS')
    def test_empty_or_bad_input_refuses(self):
        for c in ([],['x','x'],['x','y','z']):
            with self.assertRaises(ValueError):compare_word('x',dict(source_candidates=c,literal_certified=False))
        with self.assertRaises(ValueError):aggregate([])
