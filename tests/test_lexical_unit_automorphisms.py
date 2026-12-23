import unittest
from src.statistics.lexical_unit_automorphisms import automorphisms,transform_key
class Cases(unittest.TestCase):
    def test_connected_not_unique(self):self.assertEqual(len(automorphisms([[0,1],[1,0]],[0,1])['automorphisms']),2)
    def test_asymmetric_chain(self):self.assertEqual(len(automorphisms([[0,1],[1,2]],[0,1,2])['automorphisms']),1)
    def test_disjoint_pairs(self):self.assertEqual(len(automorphisms([[0,1],[2,3]],[0,1,2,3])['automorphisms']),2)
    def test_unused_slots_not_messages(self):self.assertEqual(len(automorphisms([[0,1]],[0,1,2,3])['automorphisms']),2)
    def test_empty_vocabulary(self):self.assertEqual(len(automorphisms([],[0,1,2])['automorphisms']),6)
    def test_cap_retains_sound_maps(self):r=automorphisms([[0,1],[1,0]],[0,1],max_permutations=1);self.assertEqual(r['status'],'CENSORED');self.assertEqual(len(r['automorphisms']),1)
    def test_key_transform(self):self.assertEqual(transform_key([[0,'0'],[1,'01']],[[0,1],[1,0]]),[[0,'01'],[1,'0']])
    def test_invalid_alias_refused(self):
        with self.assertRaises(ValueError):transform_key([[0,'x'],[1,'x']],[[0,1],[1,0]])
if __name__=='__main__':unittest.main()
