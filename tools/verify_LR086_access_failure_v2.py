"""Preserve first fixture failure; supply the required acquisition-config URL."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR086_fixture_environment_fix.json')['bindings'])
code=Path('tools/verify_LR086_access_failure.py').read_text(encoding='utf8')
assert code.count('cfg={})')==1
code=code.replace('cfg={})',"cfg={'url':'https://example.org/dir/page'})")
exec(compile(code,'LR086_fixture_environment_v2','exec'))
