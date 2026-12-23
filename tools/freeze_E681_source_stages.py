from pathlib import Path
from datetime import datetime,timezone
import sys,ast,importlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E681_'+n+'.json')['bindings'])
stage=sys.argv[1];ext={}
if stage=='source_code':
    paths=['tools/trace_E681_source_paint.py','tools/freeze_E681_source_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
    for name in ['fontTools','fontTools.ttLib.ttFont','fontTools.ttLib.ttGlyphSet','fontTools.pens.boundsPen','fontTools.pens.basePen']:
        p=Path(importlib.import_module(name).__file__).resolve();ext[p.as_posix()]=sha(p)
elif stage=='source_output':
    verify_bindings(load('data/metadata/E681_source_code_freeze.json')['bindings']);check_guard('E681_SOURCE_PAINT_STATE_TRACE');paths=[p.as_posix() for p in Path('results/E681/v1/SOURCE').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E681_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},external_runtime_bindings=ext,no_answer_values_or_key_changes=True))
