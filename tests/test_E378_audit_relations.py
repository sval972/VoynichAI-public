import unittest
from tools.E378_audit_relations import profile,join
class Relations(unittest.TestCase):
    def test_order_not_bag(self):self.assertNotEqual(profile('aab'),profile('aba'))
    def test_final_forms_distinct(self):self.assertEqual(profile('מם'),profile('ab'))
    def test_shared_letter(self):self.assertEqual(join(['ab','ba'],[['xy'],['yx']])['keys'],[[['a','x'],['b','y']]])
    def test_injective(self):self.assertEqual(join(['a','b'],[['x'],['x']])['keys'],[])
    def test_no_domain(self):self.assertEqual(join(['a','ab'],[['x'],[]])['keys'],[])
    def test_ambiguity(self):self.assertEqual(len(join(['a','b'],[['x','y'],['x','y']])['keys']),2)
    def test_cap_not_zero(self):self.assertEqual(join(['a'],[['x','y']],1)['status'],'CENSORED_AUDIT')
    def test_invalid_domain(self):
        with self.assertRaises(ValueError):join(['aa'],[['xy']])
