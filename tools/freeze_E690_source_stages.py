from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E690_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='source_code':
    verify_bindings(load('data/metadata/E690_qualification_freeze.json')['bindings']);paths=['tools/prepare_E690_source_runs.py','tools/scan_E690_source_windows.py','tools/freeze_E690_source_stages.py']
elif stage=='source_input':
    verify_bindings(load('data/metadata/E690_source_code_freeze.json')['bindings']);check_guard('E690_LITERAL_MEDICAL_SOURCE_RUNS');paths=[p.as_posix() for p in Path('results/E690/v1/INPUT').iterdir() if p.is_file()]
elif stage=='source_output':
    verify_bindings(load('data/metadata/E690_source_input_freeze.json')['bindings']);check_guard('E690_COMPLETE_SOURCE_BOUNDARY_WINDOWS');paths=[p.as_posix() for p in Path('results/E690/v1/ANALYSIS').iterdir() if p.is_file()]
elif stage=='evaluation_code':
    verify_bindings(load('data/metadata/E690_source_output_freeze.json')['bindings']);paths=['tools/evaluate_E690_fixed_word_questions.py']
elif stage=='evaluation_output':
    verify_bindings(load('data/metadata/E690_evaluation_code_freeze.json')['bindings']);check_guard('E690_FROZEN_BOUNDARY_SUPPORT_EVALUATION');paths=[p.as_posix() for p in Path('results/E690/v1/EVALUATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E690_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},no_new_dictionary_or_native_decoding=True))
