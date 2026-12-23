import unittest
from fractions import Fraction as F
from itertools import product
from tools.E242_supplied_length_helpers import factory,gates,rescale_record
from tools.run_E211_context_graph import serialize
W={p:F(1) for n in (1,2,3) for p in product('ab',repeat=n)}
def toy(normalized):return factory({'x':['a','b'],'xx':['aa','b']},W,F(3,100),normalized)
def records():return [dict(rate='0',exact=True,known_truth_retained=True,decoded_length=120)]
def groups():return [dict(kind='natural',rate='0.03',arm='MATCHING_TRIGRAM',language=l,edit_errors=0,old_edit_errors=0 if l=='LA' else 2,exact_messages=4,old_exact_messages=4 if l=='LA' else 3) for l in ('LA','EN')]
class SuppliedLength(unittest.TestCase):
    def test_within_length_scale(self):
        a=toy(False).parse_length(['xx'],2);b=toy(True).parse_length(['xx'],2);self.assertEqual(a['selected_plaintext'],b['selected_plaintext']);self.assertEqual(b['total_weight'],a['total_weight']/23**2)
    def test_record_scale(self):
        a=toy(False).parse_length(['xx'],2);b=toy(True).parse_length(['xx'],2);self.assertEqual(serialize(rescale_record(serialize(a),True)),serialize(b))
    def test_scale_roundtrip(self):
        a=toy(False).parse_length(['xx'],2);b=rescale_record(serialize(a),True);self.assertEqual(serialize(rescale_record(serialize(b),False)),serialize(a))
    def test_missing_scale(self):
        a=toy(False).parse_length(['x'],10);b=rescale_record(serialize(a),True);self.assertIsNone(b['best_path_weight']);self.assertEqual(b['total_weight'],0)
    def test_flag_literal(self):
        with self.assertRaises(ValueError):factory({'x':['a','b']},W,0,1)
    def test_gate_pass(self):self.assertTrue(all(gates(records(),groups()).values()))
    def test_equal_errors_fail_strict(self):
        g=groups();g[1]['edit_errors']=2;self.assertFalse(gates(records(),g)['strict_pooled_matching_improvement'])
    def test_improvement_not_exact(self):
        g=groups();g[1]['edit_errors']=1;g[1]['exact_messages']=3;r=gates(records(),g);self.assertTrue(r['strict_pooled_matching_improvement']);self.assertFalse(r['all_eight_natural_matching_exact'])
    def test_one_language_regresses(self):
        g=groups();g[0]['edit_errors']=1;self.assertFalse(gates(records(),g)['matching_no_worse_each'])
    def test_zero_regresses(self):
        r=records();r[0]['exact']=False;self.assertFalse(gates(r,groups())['all_zero_exact'])
    def test_truth_missing(self):
        r=records();r[0]['known_truth_retained']=False;self.assertFalse(gates(r,groups())['all_truth_retained'])
    def test_length_wrong(self):
        r=records();r[0]['decoded_length']=119;self.assertFalse(gates(r,groups())['all_supplied_lengths_respected'])
if __name__=='__main__':unittest.main()
