import unittest
from src.statistics.composite_sign_controls import ngram_rankings,make_codebook,encode_literal,alias_certificates,first_distinct_indices,novelty_role
class Tests(unittest.TestCase):
    def test_overlap(self):self.assertEqual(ngram_rankings(['aaaa'],[2])[2],[{'value':'aa','count':3}])
    def test_no_cross_word(self):self.assertEqual(ngram_rankings(['a','b'],[2])[2],[])
    def test_tie(self):self.assertEqual([x['value'] for x in ngram_rankings(['ba','ab'],[2])[2]],['ab','ba'])
    def test_longest(self):
        r=encode_literal('abab',[[0,'a'],[1,'b'],[2,'ab'],[3,'aba']]);self.assertEqual(r['canonical_units'],[3,1])
    def test_repeat_units(self):self.assertEqual(encode_literal('abab',[[0,'a'],[1,'b'],[2,'ab']])['canonical_units'],[2,2])
    def test_literal_unicode(self):
        self.assertEqual(encode_literal('é',[[0,'é']])['status'],'TEACHER_UNDEFINED')
    def test_unknown(self):
        r=encode_literal('ac',[[0,'a'],[1,'b']]);self.assertIsNone(r['canonical_units']);self.assertEqual(r['unknown_characters'],['c'])
    def test_seed_only_relabels(self):
        a=make_codebook(['abab'],[2],3);b=make_codebook(['abab'],[2],4);self.assertEqual(sorted(dict(a['bindings']).values()),sorted(dict(b['bindings']).values()))
        for d in [a,b]:
            r=encode_literal('abab',d['bindings']);self.assertEqual(''.join(dict(d['bindings'])[u] for u in r['canonical_units']),'abab')
    def test_alias_deterministic_reading(self):
        key=[[0,'a'],[1,'b'],[2,'ab']];c=alias_certificates(key)[0]
        self.assertNotEqual(c['composite_units'],c['single_units'])
        self.assertEqual(''.join(dict(key)[u] for u in c['composite_units']),''.join(dict(key)[u] for u in c['single_units']))
    def test_first_distinct(self):self.assertEqual(first_distinct_indices(['a','a','b','c'],2),[0,2])
    def test_roles_partition(self):
        self.assertEqual([novelty_role(w,{'a'},{'a','b'}) for w in ['a','b','c']],['ANCHOR_TYPE','DESIGN_OTHER_TYPE','NEW_AFTER_DESIGN'])
    def test_inventory_cap(self):
        with self.assertRaises(ValueError):make_codebook(['ab'],[2],1,max_units=2)
    def test_missing_single_rejected(self):
        with self.assertRaises(ValueError):encode_literal('ab',[[0,'ab']])
if __name__=='__main__':unittest.main()

