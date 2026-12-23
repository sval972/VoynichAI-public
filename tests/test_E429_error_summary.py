import unittest
from fractions import Fraction
from src.statistics.optimal_edit_attribution import alignment_attribution
from tools.E429_error_summary import category,summarize,value
class Fixtures(unittest.TestCase):
    def rec(self,a,b):return dict(kind='source',attribution=alignment_attribution(list(map(ord,a)),list(map(ord,b))))
    def test_categories(self):
        for c,k in [('a','letter'),('\u0303','mark'),(' ','whitespace'),('.','punctuation'),('3','number'),('⁊','punctuation'),('$','other')]:self.assertEqual(category(ord(c)),k)
    def test_ambiguity(self):
        s=summarize([self.rec('aaa','aa')]);self.assertEqual(s['groups']['source']['ambiguous_alignments'],1);self.assertEqual(value(s['groups']['source']['operation_expectations']['delete']),1)
    def test_unicode_literal(self):
        s=summarize([self.rec('a\u0303','a')]);m=next(z for z in s['categories'] if z['diagnostic_class']=='mark');self.assertEqual(m['reference_support'],1);self.assertEqual(value(m['reference_error_rate']),1)
    def test_insertion_excluded_from_ref_rate(self):
        s=summarize([self.rec('a','a\u0303')]);m=next(z for z in s['categories'] if z['diagnostic_class']=='mark');self.assertIsNone(m['reference_error_rate']);self.assertEqual(value(m['insert']),1)
    def test_substitution_balances(self):
        s=summarize([self.rec('ab','ba')]);self.assertEqual(sum(value(z['expected_substitutions']) for z in s['substitution_pairs']),Fraction(2,3))
    def test_empty(self):
        s=summarize([self.rec('','')]);self.assertEqual(len(s['categories']),6);self.assertEqual(s['groups']['source']['edit_errors'],0)
if __name__=='__main__':unittest.main()
