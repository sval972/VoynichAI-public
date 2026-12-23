from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','framing_freeze','syntax_repair_v2','framing_output_v2_freeze']:verify_bindings(load('data/metadata/E676_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='code':
    paths=['src/corpus/pdf_font_resources.py','tests/test_pdf_font_resources.py','tools/frame_E676_recursive_v3.py','tools/freeze_E676_recursive_v3.py']
    for path in paths:ast.parse(Path(path).read_text(encoding='utf8'))
    name='recursive_v3'
elif stage=='output':
    verify_bindings(load('data/metadata/E676_recursive_v3_freeze.json')['bindings']);check_guard('E676_RECURSIVE_FONT_FRAMING_V3');paths=[p.as_posix() for p in Path('results/E676/v1/FRAMING_V3').iterdir() if p.is_file()];name='recursive_v3_output'
else:raise ValueError(stage)
p=Path('data/metadata/E676_'+name+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},original_parent_only_inventory_preserved=True,reason='Page resources alone omit nested Form fonts; preserve ambiguity across resource scopes and restore graphics/form font state',before_any_cell_code_value_join=True))
