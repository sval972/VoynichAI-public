from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','recursive_v3_output_freeze','geometry_output_freeze','cell_annotations_freeze']:verify_bindings(load('data/metadata/E676_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='code':
    paths=['src/corpus/published_table_bridge.py','tests/test_published_table_bridge.py','tools/associate_E676_cells.py','tools/freeze_E676_association.py']
    for path in paths:ast.parse(Path(path).read_text(encoding='utf8'))
    name='association_code'
elif stage=='output':
    verify_bindings(load('data/metadata/E676_association_code_freeze.json')['bindings']);check_guard('E676_PUBLISHED_TABLE_CELL_ASSOCIATION');paths=[p.as_posix() for p in Path('results/E676/v1/ASSOCIATION').iterdir() if p.is_file()];name='association_output'
else:raise ValueError(stage)
p=Path('data/metadata/E676_'+name+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},no_cross_font_glyph_or_answer_fitted_alias=True))
