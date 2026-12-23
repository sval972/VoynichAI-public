from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E656_code_freeze.json')['bindings'])
assert not Path('results/E656/v1').exists()
Path('results/E656').mkdir(exist_ok=False)
dump(Path('logs/E656_output_parent_setup_repair.json'),dict(utc=datetime.now(timezone.utc).isoformat(),original_worker_unchanged=True,original_failure_before_source_context_aggregation=True,physical_errors=False,reason='Missing results/E656 parent;14fixtures already passed',new_guard='E656_TRAIN_SHORT_CONTEXT_AUDIT_V2'))
audit=Path('tools/verify_E656_contexts.py').read_text(encoding='utf8').replace("check_guard('E656_TRAIN_SHORT_CONTEXT_AUDIT')","check_guard('E656_TRAIN_SHORT_CONTEXT_AUDIT_V2')")
Path('tools/verify_E656_contexts_v2.py').write_text(audit,encoding='utf8')
dump(Path('data/metadata/E656_setup_repair_freeze_v2.json'),dict(bindings={p:sha(p) for p in ['tools/repair_E656_output_parent_v2.py','tools/verify_E656_contexts_v2.py','tools/freeze_E656_output_v2.py','logs/E656_output_parent_setup_repair.json','logs/storage_resume_2026_10_03/E656_TRAIN_SHORT_CONTEXT_AUDIT.log','logs/storage_resume_2026_10_03/E656_TRAIN_SHORT_CONTEXT_AUDIT_guard.json']}))

