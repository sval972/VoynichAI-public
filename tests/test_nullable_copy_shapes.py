import unittest,copy
from src.statistics.nullable_copy_shapes import decode_nullable,nullable_parameters,nullable_accepts,nullable_signature,role_union
class Tests(unittest.TestCase):
    def decode(self,units,key,initial='B'):return decode_nullable(units,key,{'A','B','C'},initial)
    def accept(self,word,root,roles,e=2,L=1):return nullable_accepts(word,nullable_parameters(root,e,roles,L))
    def test_null_preserves_memory(self):self.assertEqual(self.decode('ab',{'a':'','b':None})['text'],'B')
    def test_null_does_not_add_length(self):self.assertEqual(self.decode('a',{'a':''})['text'],'')
    def test_empty_copy_reset(self):self.assertEqual(self.decode('ab',{'a':'','b':None},None)['status'],'UNDEFINED_COPY_CONTEXT')
    def test_multi_copy(self):self.assertEqual(self.decode('abcabc',{'a':None,'b':None,'c':'A'})['text'],'BBAAAA')
    def test_nullable_prefix_shape(self):self.assertTrue(self.accept('BAAA','abc',{'a':'NULL','b':'COPY','c':'LITERAL'}))
    def test_null_after_literal(self):self.assertTrue(self.accept('AAAA','cab',{'a':'NULL','b':'COPY','c':'LITERAL'}))
    def test_all_null_empty(self):self.assertTrue(self.accept('','ab',{'a':'NULL','b':'NULL'}))
    def test_all_null_nonempty(self):self.assertFalse(self.accept('AA','ab',{'a':'NULL','b':'NULL'}))
    def test_null_and_copy(self):self.assertTrue(self.accept('BB','ab',{'a':'NULL','b':'COPY'}))
    def test_all_copy_not_constant(self):self.assertFalse(self.accept('AB','ab',{'a':'NULL','b':'COPY'}))
    def test_multi_copy_shape(self):self.assertTrue(self.accept('BBAAAA','abc',{'a':'COPY','b':'COPY','c':'LITERAL'}))
    def test_prefix_unequal(self):self.assertFalse(self.accept('BCAAAA','abc',{'a':'COPY','b':'COPY','c':'LITERAL'}))
    def test_r0_power(self):self.assertTrue(self.accept('ABAB','abc',{'a':'LITERAL','b':'NULL','c':'LITERAL'}))
    def test_r0_nonpower(self):self.assertFalse(self.accept('ABBA','abc',{'a':'LITERAL','b':'NULL','c':'LITERAL'}))
    def test_wrong_length(self):self.assertFalse(self.accept('AAA','ab',{'a':'LITERAL','b':'NULL'}))
    def test_same_role_repeated_unit(self):self.assertEqual(nullable_parameters('aba',2,{'a':'NULL','b':'LITERAL'},2)['null_positions'],2)
    def test_bad_role(self):
        with self.assertRaises(ValueError):nullable_parameters('a',2,{'a':'OTHER'},1)
    def test_bad_root(self):
        with self.assertRaises(ValueError):nullable_parameters('',2,{},1)
    def test_immutability(self):
        roles={'a':'NULL','b':'COPY'};old=copy.deepcopy(roles);nullable_parameters('ab',2,roles,1);self.assertEqual(roles,old)
    def test_signature(self):self.assertEqual(nullable_signature(nullable_parameters('ab',2,{'a':'NULL','b':'COPY'},1)),(2,1,0,1,1))
    def test_existential_one_good(self):self.assertEqual(role_union([dict(neighbor_source_row_ids=[],null_unit_types=0),dict(neighbor_source_row_ids=[9],null_unit_types=1)])['status'],'WEAK_WORD_ROLE_UNION_PASS')
    def test_existential_all_fail(self):self.assertEqual(role_union([dict(neighbor_source_row_ids=[],null_unit_types=0)])['status'],'NO_WORD_ROLE_UNION_NEIGHBOR')
    def test_union_minimum_null(self):self.assertEqual(role_union([dict(neighbor_source_row_ids=[2,9],null_unit_types=2),dict(neighbor_source_row_ids=[9],null_unit_types=1)])['minimum_null_unit_types'],1)
    def test_union_deduplicates(self):self.assertEqual(role_union([dict(neighbor_source_row_ids=[2,9],null_unit_types=2),dict(neighbor_source_row_ids=[9],null_unit_types=1)])['neighbor_source_row_ids'],[2,9])
