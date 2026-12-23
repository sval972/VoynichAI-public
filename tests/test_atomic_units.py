import unittest
from src.corpus.atomic_units import UnitMap
HEADER='##BIT  STA1 Eva-\n#=~\n<(comment)>\n#(comment) \n'
class AtomicUnitTests(unittest.TestCase):
    def mapping(self,body):return UnitMap(HEADER+body)
    def test_rule_priority_is_global(self):
        m=self.mapping('E1 i\nC1 r\nF2 ii\nG2 iii\nG3 iir\nH3 iiir\n')
        self.assertEqual(m.encode('iiiiir')[0],['F2','H3'])
        self.assertEqual(m.decode(m.encode('iiiiir')[0]),'iiiiir')
    def test_stable_equal_length_priority(self):
        a=self.mapping('A1 a\nB1 b\nC1 c\nD1 ab\nE1 bc\n')
        b=self.mapping('A1 a\nB1 b\nC1 c\nE1 bc\nD1 ab\n')
        self.assertEqual(a.encode('abc')[0],['D1','C1'])
        self.assertEqual(b.encode('abc')[0],['A1','E1'])
    def test_spans_and_non_cascading(self):
        m=self.mapping('E1 e\nK2 ee\nM1 eee\nN1 eeee\n')
        units,spans=m.encode('eeeee')
        self.assertEqual(units,['N1','E1']);self.assertEqual([(s['start'],s['end']) for s in spans],[(0,4),(4,5)])
        self.assertEqual([s['rule_line'] for s in spans],[8,5])
    def test_atomic_not_serialized_bytes(self):
        m=self.mapping('J1 e\nK2 ee\n')
        self.assertEqual(m.unpack('K2J1'),['K2','J1'])
        for value in ['K','ZZ','K2x','',42]:
            with self.assertRaises(ValueError):m.unpack(value)
        for value in ['K2',['K','2'],[],['Z9']]:
            with self.assertRaises(ValueError):m.decode(value)
    def test_markup_boundary_and_uncertainty_refusal(self):
        m=self.mapping('A1 a\nB1 b\nX1 {ab}\nZ1 ?\n')
        for token in ['a.b','a,b','a b','a?','{ab}',"a'",'A','@123;','a\nb','']:
            with self.assertRaises(ValueError):m.encode(token)
        self.assertEqual(m.encode('ab')[0],['A1','B1'])
    def test_malformed_or_ambiguous_map_rejected(self):
        for body in ['A1 a\nA1 b\n','A1 a\nB1 a\n','A0 a\n','A1 a extra\n','']:
            with self.assertRaises(ValueError):self.mapping(body)
        with self.assertRaises(ValueError):UnitMap(HEADER.replace('Eva-','v101')+'A1 a\n')
    def test_unmapped_no_passthrough(self):
        m=self.mapping('A1 a\n')
        with self.assertRaises(ValueError):m.encode('ab')
    def test_roundtrip_does_not_mean_all_unit_sequences_canonical(self):
        m=self.mapping('J1 e\nK2 ee\n')
        self.assertEqual(m.decode(['J1','J1']),m.decode(['K2']))
        self.assertFalse(m.canonical(['J1','J1']));self.assertTrue(m.canonical(['K2']))
if __name__=='__main__':unittest.main()
