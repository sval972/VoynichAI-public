import unittest
from fractions import Fraction as F
from itertools import product
from tools.E226_unknown_language_helpers import validate_request,initial_keys,solve

class Tests(unittest.TestCase):
    def request(self):return dict(request_id='0'*24,streams=[[0]*120]*4)
    def weights(self):return {t:F(1) for n in (1,2,3) for t in product(range(23),repeat=n)}
    def common(self):return [list(range(23)) for _ in range(3)]
    def test_source_language_and_truth_refused(self):
        for name in ('language','truth_key','kind'):
            r=self.request();r[name]='LA'
            with self.assertRaises(ValueError):validate_request(r)
    def test_incomplete_request_refused(self):
        for streams in ([[0]*120],[[0]*119]*4,[[True]*120]*4):
            r=self.request();r['streams']=streams
            with self.assertRaises(ValueError):validate_request(r)
    def test_candidate_specific_frequency_start(self):
        a=initial_keys(self.request(),[100]+[1]*22,self.common());b=initial_keys(self.request(),[1]*22+[100],self.common());self.assertEqual(a[0][0],0);self.assertEqual(b[0][0],22);self.assertEqual(a[1:],b[1:])
    def test_seeds_complete_deterministic(self):
        a=initial_keys(self.request(),list(range(23)),self.common());self.assertEqual(a,initial_keys(self.request(),list(range(23)),self.common()));self.assertTrue(all(sorted(k)==list(range(23)) for k in a))
    def test_exact_model_tie_preserves_ambiguity(self):
        w=self.weights();z=solve(self.request(),{'LA':w,'EN':w},{m:[1]*23 for m in ('LA','EN')},self.common());self.assertIsNone(z['selected_model']);self.assertTrue(z['model_identity_ambiguous']);self.assertEqual(z['winning_models'],['EN','LA']);self.assertEqual(z['proposal_evaluations'],2024)
    def test_higher_exact_profile_selected(self):
        a=self.weights();b=dict(a);b[0,]=F(2);z=solve(self.request(),{'LA':b,'EN':a},{m:[100]+[1]*22 for m in ('LA','EN')},self.common());self.assertEqual(z['selected_model'],'LA');self.assertEqual(z['selected_score'],16)

if __name__=='__main__':unittest.main()
