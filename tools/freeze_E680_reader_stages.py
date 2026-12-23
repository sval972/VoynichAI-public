from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E680_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='bridge_code':
    verify_bindings(load('data/metadata/E680_reader_script_derivation.json')['bindings']);paths=['tools/build_E680_alias_bridge.py','tools/build_E680_source_lattices.py','tools/evaluate_E680_frozen_lattices.py','tools/compare_E680_baseline.py','tools/freeze_E680_reader_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='bridge_output':
    verify_bindings(load('data/metadata/E680_bridge_code_freeze.json')['bindings']);check_guard('E680_QUALIFIED_SOURCE_ALIAS_BRIDGE');paths=[p.as_posix() for p in Path('results/E680/v1/BRIDGE').iterdir() if p.is_file()]
elif stage=='source_code':
    verify_bindings(load('data/metadata/E680_bridge_output_freeze.json')['bindings']);paths=['tools/build_E680_source_lattices.py','tools/evaluate_E680_frozen_lattices.py','tools/compare_E680_baseline.py','src/corpus/supplied_context_lattice.py','src/statistics/answer_count_projection.py','data/metadata/E680_bridge_output_freeze.json']
elif stage=='source_output':
    verify_bindings(load('data/metadata/E680_source_code_freeze.json')['bindings']);check_guard('E680_SOURCE_ONLY_LATTICES');paths=[p.as_posix() for p in Path('results/E680/v1/SOURCE').iterdir() if p.is_file()];assert load('results/E680/v1/SOURCE/summary.json')['status']=='COMPLETE'
elif stage=='evaluation_output':
    verify_bindings(load('data/metadata/E680_source_output_freeze.json')['bindings']);check_guard('E680_FROZEN_LITERAL_ANSWER_COMPARISON');paths=[p.as_posix() for p in Path('results/E680/v1/EVALUATION').iterdir() if p.is_file()]
elif stage=='baseline_output':
    verify_bindings(load('data/metadata/E680_evaluation_output_freeze.json')['bindings']);check_guard('E680_BASELINE_PAIRED_COMPARISON');paths=[p.as_posix() for p in Path('results/E680/v1/BASELINE').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E680_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},no_answer_guided_source_key_change=True))
