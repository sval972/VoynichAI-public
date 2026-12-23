import unittest,copy,random
from src.statistics.redistributed_order import join_slots,chunks,orders
class RedistributedOrderTests(unittest.TestCase):
 def setUp(self):self.n=[dict(token_id='EN|NUM|NUM.1.1|0',book='NUM',block=0,ciphertext='ab',target='truth'),dict(token_id='EN|NUM|NUM.1.1|1',book='NUM',block=0,ciphertext='cd',target='other')]
 def test_strip_natural_truth(self):self.assertNotIn('target',join_slots(self.n)[0])
 def test_allowed_redistribution(self):
  x=join_slots(self.n);x[0]['ciphertext']='ac';x[1]['ciphertext']='bd';self.assertEqual(join_slots(self.n,x),x)
 def test_reject_synthetic_truth(self):
  with self.assertRaises(ValueError):join_slots(self.n,self.n)
 def test_reject_id_reorder(self):
  with self.assertRaises(ValueError):join_slots(self.n,list(reversed(join_slots(self.n))))
 def test_reject_length_and_counts(self):
  for word in ['a','zz']:
   x=join_slots(self.n);x[0]['ciphertext']=word
   with self.assertRaises(ValueError):join_slots(self.n,x)
 def test_segment_boundaries(self):
  self.assertEqual(len(chunks(join_slots(self.n))),1);x=join_slots(self.n);x[1]['block']=1;self.assertEqual(len(chunks(x)),2)
 def test_same_slot_orders(self):
  r=[dict(lengths=[1,2,1,2]),dict(lengths=[3,3])]
  for f in ['ALL','LENGTH']:
   for j in range(100):self.assertEqual(orders(r,'EN_LETTERS',f,j),orders(copy.deepcopy(r),'EN_LETTERS',f,j))
 def test_frozen_seed(self):
  r=[dict(lengths=[1]*4)];rng=random.Random(980000+10000+2);p=list(range(4));rng.shuffle(p);self.assertEqual(orders(r,'EN_LETTERS','ALL',2),[p])
