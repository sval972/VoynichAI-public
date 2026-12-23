from pathlib import Path
import sys,runpy
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E578_audit_import_recovery.json')['bindings'])
runpy.run_path('tools/verify_E578_known.py',run_name='__main__')
