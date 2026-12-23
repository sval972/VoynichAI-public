import unittest,itertools
from src.statistics.conditional_option_table import build_table

class ConditionalTableTests(unittest.TestCase):
    def spec(self,words=None,groups=None):return dict(plaintext_words=words or [[0,1]],observed_option_groups=groups or [['ab']],unit_inventory=[0,1,2],atom_alphabet=list('ab'),max_codeword_length=2)
    def test_new_binding(self):self.assertEqual(build_table(self.spec(),0,[[0,'a']])['rows'],[dict(bindings=[[1,'b']],supports=[(0,0)])])
    def test_base_certain(self):self.assertTrue(build_table(self.spec([[0]],[['a']]),0,[[0,'a']])['whole_base_cylinder_supported'])
    def test_injection(self):self.assertEqual(build_table(self.spec([[1]],[['a']]),0,[[0,'a']])['rows'],[])
    def test_repeat(self):self.assertEqual(build_table(self.spec([[1,1]],[['bb']]),0,[[0,'a']])['rows'][0]['bindings'],[[1,'b']])
    def test_OR(self):self.assertEqual(build_table(self.spec(groups=[['ab','ba']]),0,[[0,'a']])['rows'][0]['bindings'],[[1,'b']])
    def test_censor_not_negative(self):self.assertEqual(build_table(self.spec([[1]],[['b']]),0,[[0,'a']],max_nodes=1)['status'],'CENSORED')
    def test_bad_key(self):
        with self.assertRaises(ValueError):build_table(self.spec(),0,[[0,'a'],[1,'a']])
    def test_full_key_cylinder_oracle(self):
        pool=['a','b','aa','ab','ba','bb'];full=[dict(enumerate(v)) for v in itertools.permutations(pool,3)];bases=[[]]+[[[0,v]] for v in pool]+[[[0,'a'],[1,v]] for v in pool if v!='a'];profiles=[[[0],[1],[2]],[[0,1],[1,0],[0,0]],[[0,1,2],[1,1]]];groups=[['a'],['aa'],['ab'],['ba'],['bb'],['a','ab'],['ab','ba']];count=0
        for base,words,group in itertools.product(bases,profiles,groups):
            s=self.spec(words,[group]);r=build_table(s,0,base);self.assertEqual(r['status'],'COMPLETE');b=dict(base)
            for k in full:
                if not all(k[u]==v for u,v in b.items()):continue
                expected=any(''.join(k[u] for u in w) in group for w in words);actual=any(all(k[u]==v for u,v in row['bindings']) for row in r['rows']);self.assertEqual(actual,expected)
            count+=1
        self.assertEqual(count,252)

if __name__=='__main__':unittest.main()
