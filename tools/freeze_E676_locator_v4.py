from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','recursive_v3_output_freeze','association_output_freeze','cell_annotations_freeze']:verify_bindings(load('data/metadata/E676_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='code':
    paths=['src/corpus/pdf_table_locator.py','tests/test_pdf_table_locator.py','tools/frame_E676_page_coordinates_v4.py','tools/freeze_E676_locator_v4.py']
    for p in paths:ast.parse(Path(p).read_text(encoding='utf8'))
elif stage=='output':
    verify_bindings(load('data/metadata/E676_locator_v4_code_freeze.json')['bindings']);check_guard('E676_PAGE_COORDINATES_V4');paths=[p.as_posix() for p in Path('results/E676/v1/FRAMING_V4').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E676_locator_v4_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},old_failed_association_preserved=True,repair='Compose enclosing Form transforms; font-aware labels replace heuristic PDF-string Unicode',no_answer_based_repair=True))
