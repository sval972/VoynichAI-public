from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','recursive_v3_output_freeze']:verify_bindings(load('data/metadata/E676_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='code':
    paths=['src/corpus/table_grid_geometry.py','tests/test_table_grid_geometry.py','tools/observe_E676_table_geometry.py','tools/freeze_E676_geometry.py']
    for path in paths:ast.parse(Path(path).read_text(encoding='utf8'))
    name='geometry_method'
elif stage=='output':
    verify_bindings(load('data/metadata/E676_geometry_method_freeze.json')['bindings']);check_guard('E676_SOURCE_TABLE_GEOMETRY');paths=[p.as_posix() for p in Path('results/E676/v1/GEOMETRY').iterdir() if p.is_file()];name='geometry_output'
else:raise ValueError(stage)
p=Path('data/metadata/E676_'+name+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_table_cell_or_code_value_association=True))
