import unittest,copy
from src.imaging.export32_controls import parameter_count32,feasible_donors
class Export32ControlTests(unittest.TestCase):
 def test_counts(self):
  self.assertEqual(parameter_count32(41,64),4704);self.assertEqual(parameter_count32(81,41),4665)
 def test_parameter_caps(self):
  for x,h in ((1,64),(257,1),(41,129),(True,64)):
   with self.assertRaises(ValueError):parameter_count32(x,h)
 def test_cyclic_first_candidate(self):
  rows={'a':dict(T=3,target_labels=[30]),'b':dict(T=3,target_labels=[31]),'c':dict(T=3,target_labels=[14])};groups={'g':['a','b','c']};self.assertEqual(feasible_donors(groups,rows),({'a':'b','b':'c','c':'a'},{'a':1,'b':1,'c':1}))
 def test_skips_infeasible_repeat_donor(self):
  rows={'a':dict(T=1,target_labels=[30]),'b':dict(T=3,target_labels=[31,31]),'c':dict(T=1,target_labels=[14])};donors,offsets=feasible_donors({'g':['a','b','c']},rows);self.assertEqual(donors['a'],'c');self.assertEqual(offsets['a'],2)
 def test_skips_identical_targets(self):
  rows={'a':dict(T=1,target_labels=[30]),'b':dict(T=1,target_labels=[30]),'c':dict(T=1,target_labels=[31])};self.assertEqual(feasible_donors({'g':['a','b','c']},rows)[0]['a'],'c')
 def test_no_distinct_target_failure(self):
  with self.assertRaises(ValueError):feasible_donors({'g':['a','b']},{k:dict(T=1,target_labels=[30]) for k in ('a','b')})
 def test_no_group_crossing_and_no_mutation(self):
  rows={k:dict(T=2,target_labels=[n]) for k,n in [('a',30),('b',31),('c',14),('d',15)]};groups={'x':['a','b'],'y':['c','d']};old=copy.deepcopy((groups,rows));d,o=feasible_donors(groups,rows);self.assertEqual(d,{'a':'b','b':'a','c':'d','d':'c'});self.assertEqual((groups,rows),old)
 def test_invalid_membership_and_targets(self):
  rows={'a':dict(T=1,target_labels=[30]),'b':dict(T=1,target_labels=[31])}
  for groups in ({'g':['a']},{'g':['a','a']},{'g':['a','b'],'h':['a','b']}):
   with self.assertRaises(ValueError):feasible_donors(groups,rows)
  for value in (dict(T=0,target_labels=[30]),dict(T=1,target_labels=[31,31]),dict(T=1,target_labels=[True]),dict(T=1,target_labels=[0])):
   bad=copy.deepcopy(rows);bad['a']=value
   with self.assertRaises(ValueError):feasible_donors({'g':['a','b']},bad)
if __name__=='__main__':unittest.main()
