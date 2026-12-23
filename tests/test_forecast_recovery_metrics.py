import unittest,copy
from fractions import Fraction
from src.statistics.exact_char_prior import read_fraction
from src.statistics.forecast_recovery_metrics import measure_forecast

def positions(values):return [dict(position=i,status='ABSTAIN_UNSEEN_UNIT' if v is None else 'EMIT',emitted_character=v) for i,v in enumerate(values)]
class Tests(unittest.TestCase):
    def test_all_correct(self):self.assertTrue(measure_forecast(positions('AB'),'AB',[2])['exact_entire_stream'])
    def test_all_wrong(self):self.assertEqual(measure_forecast(positions('BA'),'AB',[2])['wrong_emissions'],2)
    def test_all_abstain(self):self.assertIsNone(measure_forecast(positions([None,None]),'AB',[2])['conditional_emission_accuracy'])
    def test_mixed(self):
        r=measure_forecast(positions(['A','A',None]),'ABC',[3]);self.assertEqual((r['correct_emissions'],r['wrong_emissions'],r['abstentions_unseen']),(1,1,1))
    def test_ambiguous_separate(self):
        p=positions([None]);p[0]['status']='AMBIGUOUS_SAVED_KEYS';self.assertEqual(measure_forecast(p,'A',[1])['abstentions_ambiguous'],1)
    def test_placeholder_not_guess(self):
        p=positions([None]);p[0]['emitted_character']='□'
        with self.assertRaises(ValueError):measure_forecast(p,'A',[1])
    def test_emit_none_rejected(self):
        p=positions([None]);p[0]['status']='EMIT'
        with self.assertRaises(ValueError):measure_forecast(p,'A',[1])
    def test_length_rejected(self):
        with self.assertRaises(ValueError):measure_forecast(positions('A'),'AB',[2])
    def test_order_rejected(self):
        p=positions('AB');p.reverse()
        with self.assertRaises(ValueError):measure_forecast(p,'AB',[2])
    def test_ambiguity_not_exact(self):self.assertFalse(measure_forecast(positions([None]),'A',[1])['exact_entire_stream'])
    def test_correct_word(self):self.assertEqual(measure_forecast(positions('AB'),'AB',[2])['exact_reference_word_occurrences'],1)
    def test_two_errors_same_word(self):self.assertEqual(measure_forecast(positions('ZZCD'),'ABCD',[2,4])['exact_reference_word_occurrences'],1)
    def test_abstain_word_not_correct(self):self.assertEqual(measure_forecast(positions(['A',None,'C','D']),'ABCD',[2,4])['exact_reference_word_occurrences'],1)
    def test_reference_end_rejected(self):
        with self.assertRaises(ValueError):measure_forecast(positions('AB'),'AB',[1])
    def test_bool_position_rejected(self):
        p=positions('A');p[0]['position']=False
        with self.assertRaises(ValueError):measure_forecast(p,'A',[1])
    def test_conditional_vs_all(self):
        r=measure_forecast(positions(['A',None]),'AB',[2]);self.assertEqual(read_fraction(r['conditional_emission_accuracy']),1);self.assertEqual(read_fraction(r['all_positions_correct_fraction']),Fraction(1,2))
    def test_reference_oracle_explicit(self):self.assertTrue(measure_forecast(positions('A'),'A',[1])['reference_cuts_used_only_as_oracle_evaluation'])
    def test_unicode(self):self.assertEqual(measure_forecast(positions('اب'),'اب',[2])['correct_emissions'],2)
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):measure_forecast([],'',[])
    def test_immutable(self):
        p=positions('AB');old=copy.deepcopy(p);measure_forecast(p,'AB',[2]);self.assertEqual(p,old)
if __name__=='__main__':unittest.main()
