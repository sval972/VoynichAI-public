import unittest
from tools.E413_unit_parse_relation import relation
def rules():return [dict(code='A',spelling='i',source_line=1),dict(code='B',spelling='n',source_line=2),dict(code='C',spelling='in',source_line=3)]
class Relations(unittest.TestCase):
    def test_collision(self):self.assertEqual(relation('in',rules())['code_sequences'],[['A','B'],['C']])
    def test_counts(self):self.assertEqual(relation('inin',rules())['exact_total_paths'],4)
    def test_no_parse(self):self.assertTrue(relation('x',rules())['no_parse_certified'])
    def test_single(self):self.assertTrue(relation('i',rules())['unique_route_certified'])
    def test_path_cap(self):
        r=relation('in',rules(),path_cap=1);self.assertEqual(r['status'],'CENSORED');self.assertFalse(r['unique_route_certified']);self.assertEqual(r['exact_total_paths'],2)
    def test_graph_cap(self):
        r=relation('in',rules(),node_cap=1);self.assertEqual(r['status'],'CENSORED');self.assertIsNone(r['exact_total_paths']);self.assertFalse(r['no_parse_certified'])
    def test_invalid(self):
        for word,rs in [('',rules()),('i',[dict(code='A',spelling='',source_line=1)])]:
            with self.assertRaises(ValueError):relation(word,rs)
    def test_lines(self):self.assertEqual(relation('in',rules())['paths'][1][0]['source_line'],3)
