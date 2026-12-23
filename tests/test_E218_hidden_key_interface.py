import unittest
from tools.E218_hidden_key_helpers import validate_request,initial_keys,solve,models,K
REQ=dict(request_id='a'*24,language='LA',symbols=[0,1,0])
class Interface(unittest.TestCase):
 def test_reject_truth_field(self):
  with self.assertRaises(ValueError):validate_request(dict(REQ,truth='abc'))
 def test_reject_hidden_key(self):
  with self.assertRaises(ValueError):validate_request(dict(REQ,hidden_key=list(range(K))))
 def test_boolean_symbols(self):
  with self.assertRaises(ValueError):validate_request(dict(REQ,symbols=[True]))
 def test_outside_symbols(self):
  with self.assertRaises(ValueError):validate_request(dict(REQ,symbols=[23]))
 def test_empty_symbols(self):
  with self.assertRaises(ValueError):validate_request(dict(REQ,symbols=[]))
 def test_bad_language(self):
  with self.assertRaises(ValueError):validate_request(dict(REQ,language='HE'))
 def test_bad_id(self):
  with self.assertRaises(ValueError):validate_request(dict(REQ,request_id='truth'))
 def test_starts_bijective(self):
  keys=initial_keys(REQ,list(range(K)));self.assertEqual(len(keys),4);self.assertTrue(all(sorted(k)==list(range(K)) for k in keys))
 def test_seeds_repeat(self):self.assertEqual(initial_keys(REQ,[1]*K),initial_keys(REQ,[1]*K))
 def test_frequency_ties(self):
  key=initial_keys(REQ,[1]*K)[0];self.assertEqual(key[:2],[0,1])
 def test_bad_frequencies(self):
  with self.assertRaises(ValueError):initial_keys(REQ,[True]*K)
 def test_uniform_plateau_unused(self):
  r=solve(REQ,[1]*K,[[1]*K for _ in range(K)],initial_keys(REQ,[1]*K));self.assertTrue(r['all_restarts_converged']);self.assertEqual(r['selected_score'],1);self.assertTrue(all(len(z['trajectory'])==1 for z in r['restarts']));self.assertEqual(r['selected_key'],min(r['initial_keys']))
 def test_cap_preserves_start(self):
  starts=initial_keys(REQ,[1]*K);r=solve(REQ,[1]*K,[[1]*K for _ in range(K)],starts,0);self.assertTrue(all(z['key']==k for z,k in zip(r['restarts'],starts)))
 def test_wrong_number_of_starts(self):
  with self.assertRaises(ValueError):solve(REQ,[1]*K,[[1]*K for _ in range(K)],[list(range(K))])
if __name__=='__main__':unittest.main()