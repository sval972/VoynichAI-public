from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','exact_count_adapter_binding']:verify_bindings(load('data/metadata/E693_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='code':
    paths=['src/corpus/constructed_stream_control.py','tests/test_constructed_stream_control.py','tools/E693_word_position_oracle.py','tools/run_E693_input_oracle_qualification.py','tools/freeze_E693_qualification_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='output':
    verify_bindings(load('data/metadata/E693_qualification_code_freeze.json')['bindings']);check_guard('E693_ENCODER_AND_INDEPENDENT_PREFIX_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E693/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E693_qualification_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_known_source_transfer_input=True))
