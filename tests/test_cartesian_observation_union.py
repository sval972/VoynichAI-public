import unittest,itertools,copy
from src.statistics.cartesian_observation_union import unite_cartesian

class CartesianObservationUnionTests(unittest.TestCase):
    def models(self):return [dict(plaintext_words=[[0],[1]],unit_inventory=[0,1],atom_alphabet=list('ab'),max_codeword_length=2,observed_option_groups=[[a],[b],['aa']]) for a,b in itertools.product('ab',repeat=2)]
    def test_complete(self):self.assertEqual(unite_cartesian(self.models(),2)['union_model']['observed_option_groups'],[['a','b'],['a','b'],['aa']])
    def test_missing_cell(self):
        with self.assertRaises(ValueError):unite_cartesian(self.models()[:-1],2)
    def test_duplicate_cell(self):
        m=self.models();m.append(copy.deepcopy(m[0]))
        with self.assertRaises(ValueError):unite_cartesian(m,2)
    def test_non_singleton_prefix(self):
        m=self.models();m[0]['observed_option_groups'][0]=['a','b']
        with self.assertRaises(ValueError):unite_cartesian(m,2)
    def test_changed_tail(self):
        m=self.models();m[1]['observed_option_groups'][2]=['ab']
        with self.assertRaises(ValueError):unite_cartesian(m,2)
    def test_changed_alphabet(self):
        m=self.models();m[1]['atom_alphabet']=list('abc')
        with self.assertRaises(ValueError):unite_cartesian(m,2)
    def test_other_fields_immutable(self):
        for field,value in [('plaintext_words',[[0]]),('unit_inventory',[0,1,2]),('max_codeword_length',1)]:
            m=self.models();m[1][field]=value
            with self.assertRaises(ValueError):unite_cartesian(m,2)
    def test_literal_unicode_order(self):
        m=self.models()[:2]
        for s,raw in zip(m,['\ue001','\ue000']):s['atom_alphabet']=['\ue000','\ue001'];s['observed_option_groups']=[[raw]]
        r=unite_cartesian(m,1);self.assertEqual(r['union_model']['observed_option_groups'],[['\ue001','\ue000']]);self.assertEqual(m[0]['observed_option_groups'],[['\ue001']])

if __name__=='__main__':unittest.main()
