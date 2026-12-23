import unittest,ast
from pathlib import Path
from tools.E212_context_helpers_v2 import env,TracedRandom
from tools.run_positional_inventory import load
class OriginalVersionConfigurationTests(unittest.TestCase):
 def test_original_v1_no_named_cap(self):
  e=env('v1',TracedRandom(1),load('results/E201/v1/table_rows.json'));self.assertNotIn('MAX_BIGRAM_RETRIES',e)
  tree=ast.parse(Path('data/raw/LR007_naibbe/v2_sources/06_naibbe.py').read_text(encoding='utf-8-sig'))
  f=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='encrypt_naibbe')
  self.assertTrue(any(isinstance(n,ast.While) and isinstance(n.test,ast.Constant) and n.test.value is True for n in ast.walk(f)))
 def test_original_v2_named_cap(self):
  e=env('v2',TracedRandom(1),load('results/E201/v1/table_rows.json'));self.assertEqual(e['MAX_BIGRAM_RETRIES'],10000)
  tree=ast.parse(Path('data/raw/LR007_naibbe/v2_sources/07_naibbe_v2.py').read_text(encoding='utf-8-sig'))
  f=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='encrypt_naibbe')
  self.assertTrue(any(isinstance(n,ast.Name) and n.id=='MAX_BIGRAM_RETRIES' for n in ast.walk(f)))
if __name__=='__main__':unittest.main()
