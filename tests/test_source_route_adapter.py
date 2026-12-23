import unittest
from src.statistics.source_route_adapter import encode_routes, route_matrix


class AdapterTests(unittest.TestCase):
    def test_repeat_identity(self):
        x=encode_routes([['ZZ','AA','ZZ'],['AA']], 'FORWARD')
        self.assertEqual(x['unit_labels'], ['AA','ZZ'])
        self.assertEqual(x['encoded'], [[1,0,1],[0]])

    def test_reverse_whole_units(self):
        x=encode_routes([['ab','cd','ab','xy']], 'REVERSED_UNITS')
        self.assertEqual(x['oriented_code_routes'], [['xy','ab','cd','ab']])
        self.assertEqual(x['code_routes'], [['ab','cd','ab','xy']])

    def test_no_aliases(self):
        x=encode_routes([['a','aa','A']], 'FORWARD')
        self.assertEqual(len(set(x['encoded'][0])),3)

    def test_roundtrip_both_directions(self):
        for d in ['FORWARD','REVERSED_UNITS']:
            x=encode_routes([['f2','e1'],['e1','e1']],d)
            self.assertEqual([[x['unit_labels'][i] for i in row] for row in x['encoded']],x['oriented_code_routes'])

    def test_cartesian_not_shared_choice(self):
        def graph(w,rows):
            return dict(word=w,result=dict(status='COMPLETE',paths_complete=True,code_sequences=rows))
        s=dict(graphs=[graph('x',[['a'],['b']]),graph('y',[['c'],['d']])])
        self.assertEqual(route_matrix(s,['x','y']),[[['a'],['c']],[['a'],['d']],[['b'],['c']],[['b'],['d']]])

    def test_refuse_incomplete(self):
        s=dict(graphs=[dict(word='x',result=dict(status='CENSORED',paths_complete=False,code_sequences=[['a']]))])
        with self.assertRaises(ValueError): route_matrix(s,['x'])

    def test_refuse_duplicate_query_or_route(self):
        s=dict(graphs=[dict(word='x',result=dict(status='COMPLETE',paths_complete=True,code_sequences=[['a'],['a']]))])
        with self.assertRaises(ValueError): route_matrix(s,['x'])
        with self.assertRaises(ValueError): route_matrix(s,['x','x'])

    def test_input_preserved(self):
        rows=[['z','a']]; encode_routes(rows,'REVERSED_UNITS');self.assertEqual(rows,[['z','a']])

    def test_invalid_codes(self):
        for rows in [[],[[]],[[1]],[['']]]:
            with self.assertRaises(ValueError): encode_routes(rows,'FORWARD')

    def test_direction_explicit(self):
        with self.assertRaises(ValueError): encode_routes([['a']],'AUTO')
