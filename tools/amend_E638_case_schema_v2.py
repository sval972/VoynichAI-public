from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E626_independent_literals import read
verify_bindings(load('data/metadata/E638_preregistration.json')['bindings']);g=load('logs/storage_resume_2026_10_03/E638_BLIND_SPARSE_CONTROL_CURRICULUM_guard.json');assert g['worker_returncode']==1 and g['storage_events']==[] and g['stop_reason'] is None;assert not list(Path('results/E638/v1/decisions').iterdir())
paths=['tools/run_E638_sparse_controls_v2.py','tools/prepare_E638_answerfree_controls_v2.py','tools/amend_E638_case_schema_v2.py','tools/freeze_E638_outputs_v2.py','results/E638/v1/fixtures.txt','logs/storage_resume_2026_10_03/E638_BLIND_SPARSE_CONTROL_CURRICULUM_guard.json','logs/storage_resume_2026_10_03/E638_BLIND_SPARSE_CONTROL_CURRICULUM.log']+[c['source_table_path'] for c in read('results/E634/v1/cases_without_answers.jsonl.gz') if c['kind']=='KNOWN_BLIND_BASE']
p=Path('data/metadata/E638_schema_amendment_v2.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_preparation_and_fresh_search=True,bindings={x:sha(x) for x in paths},failure='V1case index has no groups field; KeyError before any decision',preserved_original_code_and_guard=True,scientific_outputs_before_failure=0,fix='Separate preparation extracts complete rows from referenced old envelopes, strips all results, freezes answer-free per-source pack; V2search reads only this pack',budgets_scope_predictions_unchanged=True,not_physical_storage_error=True))
