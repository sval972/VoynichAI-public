import unittest,copy
from src.statistics.sparse_expansion_refutation_tables import decide_sparse_tables
from src.statistics.sparse_refutation_verifier import verify_sparse_negative

class SparseRefutationTests(unittest.TestCase):
    def s(self):return dict(unit_inventory=[0,1,2],atom_alphabet=list('abc'),groups=[[[[0,'a']]],[[[0,'b']]]],max_codeword_length=2,max_expanded_units=1)
    def negative(self,s=None):
        s=s or self.s();r=decide_sparse_tables(**s);self.assertEqual(r['status'],'IMPOSSIBLE');self.assertEqual(verify_sparse_negative(**s,result=r)['status'],'VERIFIED');return s,r
    def test_all_branches_literal_DAGs(self):self.negative()
    def test_two_forced_expanded_units(self):self.negative(dict(self.s(),groups=[[[[0,'aa']]],[[[1,'bb']]]]))
    def test_base_budget_certificates(self):self.negative(dict(self.s(),groups=[[[]]],base_bindings=[[0,'aa'],[1,'bb']]))
    def test_missing_branch_rejected(self):
        s,r=self.negative();r=copy.deepcopy(r);r['branches'].pop();self.assertEqual(verify_sparse_negative(**s,result=r)['status'],'INVALID')
    def test_changed_branch_unit_rejected(self):
        s,r=self.negative();r=copy.deepcopy(r);r['branches'][0]['expanded_unit']=7;self.assertEqual(verify_sparse_negative(**s,result=r)['status'],'INVALID')
    def test_false_empty_factor_rejected(self):
        s,r=self.negative();r=copy.deepcopy(r);r['branches'][0]['reason']='EMPTY_COMPLETE_FILTERED_FACTOR';r['branches'][0]['empty_factor_index']=0;self.assertEqual(verify_sparse_negative(**s,result=r)['status'],'INVALID')
    def test_corrupt_inner_digest_rejected(self):
        s,r=self.negative();r=copy.deepcopy(r);r['branches'][0]['solver_result']['refutation']['predicate_sha256']='wrong';self.assertEqual(verify_sparse_negative(**s,result=r)['status'],'INVALID')
    def test_positive_and_censor_not_negative(self):
        s=dict(self.s(),groups=[[[[0,'a']]],[[[1,'b']]]]);p=decide_sparse_tables(**s);u=decide_sparse_tables(**s,max_nodes=1);self.assertEqual(p['status'],'POSSIBLE');self.assertEqual(u['status'],'UNKNOWN_CENSORED');self.assertEqual(verify_sparse_negative(**s,result=p)['status'],'INVALID');self.assertEqual(verify_sparse_negative(**s,result=u)['status'],'INVALID')
    def test_original_small_alphabet_scope(self):
        s=dict(self.s(),atom_alphabet=list('ab'));r=decide_sparse_tables(**s);self.assertEqual(r['status'],'UNSUPPORTED');self.assertEqual(verify_sparse_negative(**s,result=r)['status'],'INVALID')
    def test_l1_branch_scope(self):self.negative(dict(self.s(),max_codeword_length=1))

if __name__=='__main__':unittest.main()
