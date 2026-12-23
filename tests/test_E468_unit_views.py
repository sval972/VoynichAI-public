import unittest,itertools
from tools.E468_unit_views import groups,encode,decode
class ComplexUnitTests(unittest.TestCase):
    def test_literal_no_normalization(self):self.assertEqual(groups('a\u0301b','CODEPOINT'),['a','\u0301','b'])
    def test_base_mark(self):self.assertEqual(groups('a\u0301b','BASE_MARK'),['a\u0301','b'])
    def test_orphan_retention(self):self.assertEqual(groups('\u0301\u0300a','BASE_MARK'),['\u0301','\u0300','a'])
    def test_devanagari_join(self):self.assertEqual(groups('\u0915\u094d\u0937','DEVANAGARI_VIRAMA'),['\u0915\u094d\u0937'])
    def test_chain_join(self):self.assertEqual(groups('\u0915\u094d\u0937\u094d\u092e','DEVANAGARI_VIRAMA'),['\u0915\u094d\u0937\u094d\u092e'])
    def test_unqualified_heads_not_joined(self):
        self.assertEqual(groups('a\u094db','DEVANAGARI_VIRAMA'),['a\u094d','b']);self.assertEqual(groups('\u0905\u094d\u0915','DEVANAGARI_VIRAMA'),['\u0905\u094d','\u0915'])
    def test_true_key_roundtrip_length_constraint(self):
        words=['a\u0301b','a\u0301a\u0301'];p=encode(words,'BASE_MARK');self.assertEqual(decode(p),words);self.assertFalse(p['single_codepoint_length_constraints_hold']);self.assertEqual(p['words_with_multi_codepoint_units'],2)
    def test_exhaustive_small_strings(self):
        alphabet=['a','\u0301','\u0915','\u094d','\u0937']
        words=[''.join(v) for n in range(5) for v in itertools.product(alphabet,repeat=n)]
        for mode in ['CODEPOINT','BASE_MARK','DEVANAGARI_VIRAMA']:self.assertEqual(decode(encode(words,mode)),words)
    def test_bad_inputs(self):
        with self.assertRaises(ValueError):groups('a','NEW_MODE')
        with self.assertRaises(ValueError):encode([True],'BASE_MARK')
if __name__=='__main__':unittest.main()
