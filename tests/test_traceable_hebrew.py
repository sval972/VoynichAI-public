import unittest,json,hashlib
from src.corpus.traceable_hebrew import extract_hebrew
class TraceableHebrewTests(unittest.TestCase):
 def test_exact_strings(self):
  values=['כּל-אב','x\n<b>y</b>',''];raw=json.dumps({'text':values,'license':'Public Domain'},ensure_ascii=False).encode();meta,rows=extract_hebrew(raw);self.assertEqual([r['text'] for r in rows],values);self.assertEqual(meta,{'license':'Public Domain'});self.assertEqual(rows[1]['json_pointer'],'/text/1');self.assertEqual(rows[0]['value_sha256'],hashlib.sha256(values[0].encode()).hexdigest())
 def test_duplicate(self):
  with self.assertRaises(ValueError):extract_hebrew(b'{"text":[],"text":["x"]}')
 def test_nested_rejected(self):
  with self.assertRaises(ValueError):extract_hebrew(b'{"text":[["x"]]}')
