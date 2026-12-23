import unittest,json
from src.corpus.bounded_geometry_literal import decode_geometry_literal

class Tests(unittest.TestCase):
    def test_single_quotes(self):
        r=decode_geometry_literal("{'x': [1, -2.5]}");self.assertEqual(json.loads(r['canonical_JSON']),dict(x=[1,-2.5]));self.assertEqual(r['kind'],'BOUNDED_PYTHON_LITERAL')
    def test_unicode(self):self.assertEqual(json.loads(decode_geometry_literal("{u'x': u'a\\u0301'}")['canonical_JSON'])['x'],'a\u0301')
    def test_JSON(self):self.assertEqual(json.loads(decode_geometry_literal('{"x":null,"ok":true}')['canonical_JSON']),dict(x=None,ok=True))
    def test_no_calls(self):
        for s in ["__import__('os')", "{'x': print('bad')}","[x for x in []]"]:
            with self.assertRaises(ValueError):decode_geometry_literal(s)
    def test_duplicates(self):
        for s in ['{"x":1,"x":2}',"{'x':1,'x':2}"]:
            with self.assertRaises(ValueError):decode_geometry_literal(s)
    def test_size(self):
        with self.assertRaises(ValueError):decode_geometry_literal('{}',maximum_codepoints=1)
    def test_depth_nodes(self):
        with self.assertRaises(ValueError):decode_geometry_literal("{'x':[[[1]]]}",maximum_depth=2)
        with self.assertRaises(ValueError):decode_geometry_literal("{'x':[1,2,3]}",maximum_nodes=2)
    def test_nonfinite(self):
        for s in ['{"x":NaN}',"{'x':1e999}"]:
            with self.assertRaises(ValueError):decode_geometry_literal(s)
    def test_other_containers(self):
        for s in ["{'x':(1,2)}","{'x':{1,2}}","{b'x':1}"]:
            with self.assertRaises(ValueError):decode_geometry_literal(s)
    def test_no_mutation(self):
        raw="{'a': None, 'b': False}";before=raw;r=decode_geometry_literal(raw);self.assertEqual(raw,before);self.assertTrue(r['raw_source_unchanged'])

if __name__=='__main__':unittest.main()
