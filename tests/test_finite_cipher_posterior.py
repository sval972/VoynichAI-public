import unittest,copy
from fractions import Fraction as F
from src.statistics.finite_cipher_posterior import models,CODES,check_model,check_codes,latent,observations,background,posterior,splits,packet,MODEL_NAMES

class FinitePosterior(unittest.TestCase):
    def distributions(self,L,r):return {m:[latent(mod,L,k,r) for k in ((0,1),(1,0))] for m,mod in models().items()}
    def test_model_rows(self):
        for m in models().values():check_model(m)
    def test_bad_model_row(self):
        m=models()['A'];m['start']['a']=F(1,2)
        with self.assertRaises(ValueError):check_model(m)
    def test_float_model_rejected(self):
        m=models()['A'];m['start']={'a':.5,'b':.5}
        with self.assertRaises(ValueError):check_model(m)
    def test_codes_normalized(self):check_codes(CODES)
    def test_missing_pair_rejected(self):
        c=copy.deepcopy(CODES);del c['ab']
        with self.assertRaises(ValueError):check_codes(c)
    def test_bad_code_row(self):
        c=copy.deepcopy(CODES);c['a']['0']=F(1,4)
        with self.assertRaises(ValueError):check_codes(c)
    def test_bad_cipher_char(self):
        c=copy.deepcopy(CODES);c['a']={'x':F(1)}
        with self.assertRaises(ValueError):check_codes(c)
    def test_split_probabilities(self):
        for s in ('a','aa','aba','abba'):self.assertEqual(sum((p for parts,p in splits(s)),F(0)),1)
    def test_terminal_single_forced(self):self.assertEqual(splits('a'),[(('a',),F(1))])
    def test_boundary_masks(self):self.assertEqual((packet(['0','11','0'],0),packet(['0','11','0'],3)),(('0110',),('0','11','0')))
    def test_known_key_likelihoods(self):
        a=latent(models()['A'],1,(0,1),F(0));b=latent(models()['RENAMED_A'],1,(0,1),F(0));self.assertEqual(sum(r[0] for r in a['1',].values()),F(1,6));self.assertEqual(sum(r[0] for r in b['1',].values()),F(1,12))
    def test_key_marginal_symmetry(self):
        d=self.distributions(2,F(3,100))
        for obs in set(d['A'][0])|set(d['A'][1]):
            p=posterior(d,obs,2);self.assertEqual(p['evidence']['A'],p['evidence']['RENAMED_A'])
    def test_each_generation_normalizes(self):
        for mod in models().values():
            for r in (F(0),F(3,100),F(1)):
                for k in ((0,1),(1,0)):self.assertEqual(sum((v[0] for row in latent(mod,2,k,r).values() for v in row.values()),F(0)),1)
    def test_background_normalizes(self):
        for L in (1,2,3):self.assertEqual(sum((background(o,L) for o in observations(L)),F(0)),1)
    def test_observations_unique(self):
        for L in (1,2):a=list(observations(L));self.assertEqual(len(a),len(set(a)))
    def test_posterior_normalized(self):
        d=self.distributions(1,F(0))
        for obs in observations(1):p=posterior(d,obs,1);self.assertEqual(sum(p['model_posterior'].values(),F(0)),1)
    def test_plaintext_flip_tie(self):
        p=posterior(self.distributions(1,F(0)),('0',),1);self.assertEqual(p['plaintext_posterior_given_family'],{'a':F(1,2),'b':F(1,2)});self.assertFalse(p['unique_plaintext_mode'])
    def test_background_false_support_witness(self):
        p=posterior(self.distributions(1,F(0)),('0',),1);self.assertEqual(p['model_posterior']['BACKGROUND'],F(1,7));self.assertEqual(p['decision'],'FAMILY_SUPPORT');self.assertEqual(background(('0',),1),F(1,4))
    def test_unsupported_refusal(self):
        p=posterior(self.distributions(1,F(0)),('1','0'),1);self.assertEqual(p['decision'],'REFUSE');self.assertIsNone(p['plaintext_posterior_given_family'])
    def test_invalid_key(self):
        for k in ([0,0],[False,1],[0,1,2]):
            with self.assertRaises(ValueError):latent(models()['A'],1,k,F(0))
    def test_invalid_length(self):
        for L in (0,5,True,.5):
            with self.assertRaises(ValueError):latent(models()['A'],L,(0,1),F(0))
    def test_invalid_rate(self):
        for r in (-1,2,.03,True):
            with self.assertRaises(ValueError):latent(models()['A'],1,(0,1),r)
    def test_inputs_preserved(self):
        m=models()['A'];c=copy.deepcopy(CODES);before=copy.deepcopy((m,c));latent(m,2,(1,0),F(3,100),c);self.assertEqual((m,c),before)
    def test_positive_paths(self):
        for row in latent(models()['A'],2,(0,1),F(3,100)).values():
            for mass,best,bestcount,count in row.values():self.assertTrue(0<best<=mass and 1<=bestcount<=count)
    def test_outside_domain_explicit(self):
        for obs in ((),('2',),('000',)):
            with self.assertRaises(ValueError):posterior(self.distributions(1,F(0)),obs,1)
    def test_incomplete_model_prior_rejected(self):
        d=self.distributions(1,F(0));del d['A']
        with self.assertRaises(ValueError):posterior(d,('0',),1)
if __name__=='__main__':unittest.main()
