import unittest,copy
from src.statistics.order_collision import bags,disruption
from src.models.bag_key_search_v2 import initial_key
class CollisionTests(unittest.TestCase):
 def test_bags_preserved(self):
  r=[dict(token_id='a',ciphertext='\ue000\ue001'),dict(token_id='b',ciphertext='\ue001\ue000'),dict(token_id='c',ciphertext='\ue001')];self.assertEqual(bags(r),bags(r[::-1]));self.assertEqual(sum(x['weight'] for x in bags(r)),3)
 def test_identity_value_distinct(self):
  r=[dict(token_id=str(i),ciphertext='x') for i in range(4)];d=disruption(r,r[::-1]);self.assertEqual(d['identity_retained'],0);self.assertEqual(d['word_value_retained'],3)
 def test_bad_identity(self):
  with self.assertRaises(AssertionError):disruption([dict(token_id='a')],[dict(token_id='b')])
 def test_frequency_initialization(self):
  r=[dict(token_id='a',ciphertext='\ue000\ue001'),dict(token_id='b',ciphertext='\ue001')];q=dict(alphabet=['a','b'],view_index=0,fit_words=[dict(word='a',count=3),dict(word='b',count=1)],cipher_bags=bags(r));p=copy.deepcopy(q);p['cipher_bags']=bags(r[::-1]);self.assertEqual([initial_key(q,i) for i in range(4)],[initial_key(p,i) for i in range(4)])

