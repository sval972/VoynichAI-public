from fractions import Fraction as F
import unittest
from src.statistics.conditional_abbreviation_channel import ConditionalAbbreviationChannel as Model,aligned_events,MARKED,LITERAL
from tools.E267_control_spec import toy_record,toy_training,fold,decision

class ConditionalTests(unittest.TestCase):
    def model(self,variant='FULL'):return Model(variant).fit(toy_training())
    def test_reconstruct(self):self.assertEqual(len(aligned_events(toy_training()[0])),3)
    def test_bad_chunks(self):
        r=toy_record(['',''],[('x','a')]);r['outside_chunks']=[]
        with self.assertRaises(ValueError):aligned_events(r)
    def test_bad_raw(self):
        r=toy_record(['',''],[('x','a')]);r['facs']='y'
        with self.assertRaises(ValueError):aligned_events(r)
    def test_bad_expanded(self):
        r=toy_record(['',''],[('x','a')]);r['dipl']='b'
        with self.assertRaises(ValueError):aligned_events(r)
    def test_empty_marker(self):
        r=toy_record(['',''],[('','a')])
        with self.assertRaises(ValueError):aligned_events(r)
    def test_empty_expansion(self):
        r=toy_record(['',''],[('x','')])
        with self.assertRaises(ValueError):aligned_events(r)
    def test_context_offsets(self):
        r=toy_record(['','a',''],[('x','bb'),('y','a')]);self.assertEqual([c for c,e in aligned_events(r)],['START','INNER','INNER'])
    def test_no_normalization(self):
        r=toy_record(['',''],[('\u0305','A')]);self.assertEqual(aligned_events(r),[('START',(MARKED,'A','\u0305'))])
    def test_composite(self):self.assertTrue(self.model().probability('zz','ab')>0)
    def test_ambiguous(self):
        m=self.model();self.assertTrue(m.probability('x','a')>0 and m.probability('x','b')>0)
    def test_mode_restriction(self):self.assertEqual(self.model('MODE').probability('x','b'),0)
    def test_mode_tie(self):self.assertIn((MARKED,'a','y'),self.model('MODE').markers)
    def test_weights(self):
        choices=dict(self.model().choices('a',0));self.assertEqual(choices[(MARKED,'a','x')],F(7,17))
    def test_pooled_normalized(self):self.assertEqual(sum(p for e,p in self.model().choices('abb',0)),1)
    def test_position_normalized(self):self.assertEqual(sum(p for e,p in self.model('FULL_POSITION').choices('abb',0)),1)
    def test_position_mixture(self):
        m=self.model('FULL_POSITION');a=dict(m.choices('a',0));b=dict(m.choices('ba',1));self.assertNotEqual(a,b)
    def test_case(self):self.assertEqual(self.model().probability('x','A'),0)
    def test_literal_unseen(self):self.assertEqual(self.model().probability('\ue000','\ue000'),1)
    def test_empty_both(self):self.assertEqual(self.model().probability('',''),1)
    def test_empty_surface(self):self.assertEqual(self.model().probability('','a'),0)
    def test_empty_canonical(self):self.assertEqual(self.model().probability('x',''),0)
    def test_out_of_support(self):self.assertEqual(self.model().probability('q','abb'),0)
    def test_overlap(self):
        m=self.model();self.assertTrue(m.probability('zz','ab')>0);self.assertTrue(m.probability('xy','ab')>0)
    def test_duplicate_output_paths(self):
        m=Model().fit([toy_record(['',''],[('a','a')])]);self.assertEqual(m.probability('a','a'),1)
    def test_score_zero(self):self.assertIsNone(self.model().score('q','a')['nll_bits'])
    def test_score_exact(self):self.assertEqual(self.model().score('x','a')['probability_fraction'],[7,17])
    def test_invalid_alpha(self):
        with self.assertRaises(ValueError):Model(alpha=0)
    def test_invalid_variant(self):
        with self.assertRaises(ValueError):Model('OTHER')
    def test_invalid_position(self):
        with self.assertRaises(ValueError):self.model().choices('a',1)
    def test_refit(self):
        with self.assertRaises(ValueError):self.model().fit(toy_training())
    def test_fold_stable(self):self.assertEqual(fold('/pb[1]'),fold('/pb[1]'));self.assertTrue(0<=fold('/pb[1]')<5)
    def test_marker_count_inventory(self):self.assertEqual(len(self.model().markers),6)

if __name__=='__main__':unittest.main()
