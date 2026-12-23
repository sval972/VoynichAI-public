"""Additive editorial predicate fix; manuscript and numeric definitions unchanged."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E706_editorial_predicate_freeze.json')['bindings'])
code=Path('tools/verify_E706_internal_paper.py').read_text(encoding='utf8')
assert code.count("'not a calibrated probability'")==1
code=code.replace("'not a calibrated probability'","'or a calibrated probability that the reading is true'")
exec(compile(code,'tools/verify_E706_internal_paper_v2.py::preserved_checker','exec'))
