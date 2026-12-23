import unittest,copy
from src.statistics.reset_copy_reader import decode_copy,initial_unit_inventory
class Tests(unittest.TestCase):
    def test_literal(self):self.assertEqual(decode_copy('a',{'a':'AB'},set())['text'],'AB')
    def test_repeat(self):self.assertEqual(decode_copy('a:',{'a':'B',':':None},{'B'})['text'],'BB')
    def test_stack(self):self.assertEqual(decode_copy('a:::',{'a':'B',':':None},{'B'})['text'],'BBBB')
    def test_reset_operator_invalid(self):self.assertEqual(decode_copy(':',{':':None},{'B'})['status'],'UNDEFINED_COPY_CONTEXT')
    def test_ineligible(self):self.assertEqual(decode_copy('a:',{'a':'A',':':None},{'B'})['failed_position'],1)
    def test_immediate_not_previous_eligible(self):self.assertEqual(decode_copy('ba:',{'b':'B','a':'A',':':None},{'B'})['status'],'UNDEFINED_COPY_CONTEXT')
    def test_chunk_last(self):self.assertEqual(decode_copy('a:',{'a':'AB',':':None},{'B'})['text'],'ABB')
    def test_power(self):self.assertEqual(decode_copy('a:a:a:',{'a':'B',':':None},{'B'})['text'],'BBBBBB')
    def test_incoming_erased_by_literal(self):self.assertEqual(decode_copy('a:',{'a':'B',':':None},{'B'},'C')['text'],'BB')
    def test_carry_counterexample(self):self.assertEqual(decode_copy(':b:b',{':':None,'b':'B'},{'B','C'},'C')['text'],'CBBB')
    def test_empty(self):self.assertEqual(decode_copy([],{},{'B'})['text'],'')
    def test_all_copy_invalid(self):self.assertEqual(decode_copy('::',{':':None},{'B'})['status'],'UNDEFINED_COPY_CONTEXT')
    def test_erasing_rejected(self):
        with self.assertRaises(ValueError):decode_copy('a',{'a':''},set())
    def test_unknown_rejected(self):
        with self.assertRaises(ValueError):decode_copy('a',{},set())
    def test_initial_rejected(self):
        with self.assertRaises(ValueError):decode_copy([],{},{'B'},'BC')
    def test_eligible_rejected(self):
        with self.assertRaises(ValueError):decode_copy([],{},{'BC'})
    def test_unicode(self):self.assertEqual(decode_copy('a:',{'a':'λ',':':None},{'λ'})['text'],'λλ')
    def test_immutability(self):
        key={'a':'B',':':None};old=copy.deepcopy(key);decode_copy('a:',key,{'B'});self.assertEqual(key,old)
    def test_initial_inventory(self):
        r=initial_unit_inventory([dict(type_index=1,units=['a','b','b'],occurrences=3)]);self.assertEqual(r['not_initially_observed_units'],['b']);self.assertEqual(r['units'][1]['weighted_unit_positions'],6)
    def test_inventory_union(self):self.assertEqual(initial_unit_inventory([dict(type_index=1,units=['a','b'],occurrences=1),dict(type_index=2,units=['b'],occurrences=2)])['not_initially_observed_units'],[])
    def test_duplicate_type_rejected(self):
        with self.assertRaises(ValueError):initial_unit_inventory([dict(type_index=1,units=['a'],occurrences=1)]*2)
    def test_empty_units_rejected(self):
        with self.assertRaises(ValueError):initial_unit_inventory([dict(type_index=1,units=[],occurrences=1)])
