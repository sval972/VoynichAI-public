import unittest,copy
from src.statistics.frozen_literal_forecast import forecast_literals

def f(units=['x','y'],keys=[{'x':'A'}],alphabet=['A','B'],mode='OBSERVED_ONLY'):return forecast_literals(units,keys,alphabet,mode)
class Tests(unittest.TestCase):
    def test_seen_emit(self):self.assertEqual(f()['positions'][0]['emitted_character'],'A')
    def test_unseen_abstain(self):self.assertEqual(f()['positions'][1]['status'],'ABSTAIN_UNSEEN_UNIT')
    def test_consensus(self):self.assertEqual(f(['x'],[{'x':'A'},{'x':'A'}])['positions'][0]['emitted_character'],'A')
    def test_conflict(self):self.assertEqual(f(['x'],[{'x':'A'},{'x':'B'}])['positions'][0]['status'],'AMBIGUOUS_SAVED_KEYS')
    def test_no_majority(self):self.assertIsNone(f(['x'],[{'x':'A'},{'x':'A'},{'x':'B'}])['positions'][0]['emitted_character'])
    def test_single_forced(self):self.assertEqual(f(mode='SINGLE_REMAINDER_EXTENSION')['positions'][1]['emitted_character'],'B')
    def test_no_force_in_observed_only(self):self.assertEqual(f()['forced_extensions'],[])
    def test_multi_new_refusal(self):self.assertTrue(all(p['emitted_character'] is None for p in f(['y','z'],[{'x':'A'}],list('ABC'),'SINGLE_REMAINDER_EXTENSION')['positions']))
    def test_nonunique_pool_refusal(self):self.assertIsNone(f(['y'],[{'x':'A'}],list('ABC'),'SINGLE_REMAINDER_EXTENSION')['positions'][0]['emitted_character'])
    def test_observed_never_changed(self):self.assertEqual(f(mode='SINGLE_REMAINDER_EXTENSION')['positions'][0]['emitted_character'],'A')
    def test_wrong_saved_key_wrong_forced_extension(self):self.assertEqual(f(['y'],[{'x':'B'}],list('AB'),'SINGLE_REMAINDER_EXTENSION')['positions'][0]['emitted_character'],'A')
    def test_conflicting_forced_values(self):self.assertEqual(f(['y'],[{'x':'A'},{'x':'B'}],list('AB'),'SINGLE_REMAINDER_EXTENSION')['positions'][0]['status'],'AMBIGUOUS_SAVED_KEYS')
    def test_no_new_no_force(self):self.assertEqual(f(['x'],mode='SINGLE_REMAINDER_EXTENSION')['forced_extensions'],[])
    def test_scope_mismatch(self):
        with self.assertRaises(ValueError):f(['x'],[{'x':'A'},{'y':'B'}])
    def test_noninjective_rejected(self):
        with self.assertRaises(ValueError):f(['x'],[{'x':'A','y':'A'}])
    def test_outside_alphabet_rejected(self):
        with self.assertRaises(ValueError):f(['x'],[{'x':'Z'}])
    def test_duplicate_alphabet_rejected(self):
        with self.assertRaises(ValueError):f(alphabet=['A','A'])
    def test_chunk_rejected(self):
        with self.assertRaises(ValueError):f(['x'],[{'x':'AB'}])
    def test_empty_units_rejected(self):
        with self.assertRaises(ValueError):f([])
    def test_bad_mode_rejected(self):
        with self.assertRaises(ValueError):f(mode='GUESS')
    def test_impossible_input_alphabet(self):
        with self.assertRaises(ValueError):f(['y','z'])
    def test_immutable(self):
        k=[{'x':'A'}];old=copy.deepcopy(k);f(keys=k,mode='SINGLE_REMAINDER_EXTENSION');self.assertEqual(k,old)
    def test_only_now_observed_extension(self):self.assertEqual(f(['y'],mode='SINGLE_REMAINDER_EXTENSION')['forced_extensions'][0]['newly_observed_unit'],'y')
    def test_unicode(self):self.assertEqual(f(['x'],[{'x':'ا'}],['ا','ب'])['positions'][0]['emitted_character'],'ا')
if __name__=='__main__':unittest.main()
