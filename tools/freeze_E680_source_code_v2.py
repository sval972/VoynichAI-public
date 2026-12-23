from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','bridge_output_freeze','runtime_adapter_v2']:verify_bindings(load('data/metadata/E680_'+n+'.json')['bindings'])
paths=['tools/build_E680_source_lattices_v2.py','tools/evaluate_E680_frozen_lattices_v2.py','tools/compare_E680_baseline.py','tools/freeze_E680_source_code_v2.py','src/corpus/supplied_context_lattice.py','src/statistics/answer_count_projection.py','data/metadata/E680_runtime_adapter_v2.json','data/metadata/E680_bridge_output_freeze.json'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths if p.endswith('.py')];p=Path('data/metadata/E680_source_code_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_source_lattices_or_target_comparison=True,no_method_or_view_change=True))
