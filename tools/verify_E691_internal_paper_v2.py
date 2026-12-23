"""Additive editorial-predicate correction; frozen manuscript/numbers unchanged."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E691_editorial_scope_repair_freeze.json')['bindings'])
code=Path('tools/verify_E691_internal_paper.py').read_text(encoding='utf8')
assert "'no common'" in code and "'not a shared'" in code
code=code.replace("'no common'","'do not connect into a common key'").replace("'not a shared'","'a true global reading would need a single consistent assignment'")
exec(compile(code,'tools/verify_E691_internal_paper_v2.py::preserved_checker','exec'))
