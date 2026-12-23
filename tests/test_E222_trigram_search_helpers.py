import unittest
from fractions import Fraction as F
from itertools import product
from tools.E222_trigram_search_helpers import solve,models

class Tests(unittest.TestCase):
    def request(self):return dict(request_id='0'*24,language='LA',symbols=[0,1,0])
    def weights(self):return {t:F(1) for n in (1,2,3) for t in product(range(23),repeat=n)}
    def starts(self):return [list(range(23))]*4
    def test_ties(self):
        z=solve(self.request(),self.weights(),self.starts());self.assertEqual(z['chosen_restart'],0);self.assertTrue(z['all_restarts_converged'])
    def test_proposals(self):self.assertEqual(solve(self.request(),self.weights(),self.starts())['proposal_evaluations'],1012)
    def test_truth_refused(self):
        r=self.request();r['truth_key']=list(range(23))
        with self.assertRaises(ValueError):solve(r,self.weights(),self.starts())
    def test_starts_refused(self):
        with self.assertRaises(ValueError):solve(self.request(),self.weights(),self.starts()[:3])
    def test_cap_zero(self):self.assertTrue(solve(self.request(),self.weights(),self.starts(),0)['all_restarts_converged'])
    def test_export_duplicate(self):
        table=[dict(term=list(t),weight=[1,1]) for t in self.weights()];table.append(table[0]);e={l:{'3':table} for l in ('LA','EN')}
        with self.assertRaises(ValueError):models(e)

if __name__=='__main__':unittest.main()
