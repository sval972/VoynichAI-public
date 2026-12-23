from pathlib import Path
import sys,runpy
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E584_prior_unknown_reference_binding.json')['bindings'])
runpy.run_path('tools/verify_E584_smt_transfer.py',run_name='__main__')
