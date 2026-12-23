import unittest
from tools.E283_control_spec import decision,bit_metrics,summarize

def case(page,p,raw=.25):
    return dict(original_reference=dict(page_event_path=page),changed=False,RAW_probability_positive=raw>0,RAW_probability_float=raw,analyses={label:dict(evidence=p,supported=p>0,mode='a' if p else None,max_word_posterior=1. if p else None,tied_mode_words=['a'] if p else [],truth=dict(exact_mode=p>0,positive_candidate=p>0)) for label in ['UNIFORM','LATENT']})

class DensityAndTieTests(unittest.TestCase):
    def test_unequal_page_weights(self):
        m=bit_metrics([case('A',.5),case('A',.125),case('B',1/1024)],'LATENT','CANONICAL')
        self.assertAlmostEqual(m['bits_per_word'],14/3);self.assertAlmostEqual(m['equal_page_bits_per_word'],6)
    def test_zero_preserves_full_infinity(self):
        self.assertEqual(bit_metrics([case('A',.5),case('B',0)],'LATENT','CANONICAL')['bits_per_word'],'INFINITE')
    def test_finite_subset_disclosed(self):
        rows=[case('A',.5),case('B',0),case('C',.25,0)]
        m=bit_metrics(rows,'LATENT','CANONICAL',True);self.assertEqual(m['records'],1);self.assertEqual(m['pages'],1);self.assertEqual(m['bits_per_word'],1)
    def test_empty_subset_not_zero_loss(self):self.assertIsNone(bit_metrics([case('A',0)],'LATENT','CANONICAL',True)['bits_per_word'])
    def test_floating_tie_preserves_alternatives(self):
        d=decision(dict(evidence=.1,posterior={'b':.5000000000001,'a':.4999999999999}));self.assertEqual(d['mode'],'a');self.assertEqual(d['tied_mode_words'],['a','b'])
    def test_separated_mode(self):self.assertEqual(decision(dict(evidence=.1,posterior={'b':.6,'a':.4}))['mode'],'b')
    def test_zero_decision_has_no_reading(self):self.assertIsNone(decision(dict(evidence=0.,posterior={}))['mode'])
    def test_recovery_does_not_override_density_failure(self):
        rows=[case('A',.125) for _ in range(500)];fits=[dict(fit=dict(trace=[dict(penalized_objective=i*.1) for i in range(61)])) for _ in range(5)]
        s=summarize(rows,fits,427);self.assertFalse(s['predictions']['latent_full_support_density_beats_RAW']);self.assertFalse(s['joint_descriptive_pass'])

if __name__=='__main__':unittest.main()
