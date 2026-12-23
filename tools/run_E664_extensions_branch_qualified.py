from pathlib import Path
import sys,runpy
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['length_branch_code_freeze','length_branch_output_freeze']:verify_bindings(load('data/metadata/E664_'+n+'.json')['bindings'])
check_guard('E664_INDEPENDENT_LENGTH_BRANCH_AUDIT');assert load('results/E664/v1/LENGTH_BRANCH_QUALIFICATION/independent_branch_audit.json')['all_complete']
runpy.run_path('tools/run_E664_extensions.py',run_name='__main__')

