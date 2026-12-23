from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
assert load('results/E428/v1/producer_summary.json')['status']=='pass';p=Path('data/metadata/E428_completed_producer_binding_v1.json');assert not p.exists();paths=[z.as_posix() for z in Path('results/E428/v1').glob('case_*.npz')]+['results/E428/v1/case_manifest.json','results/E428/v1/canary_summary.json','results/E428/v1/producer_summary.json','results/E428/v1/endpoint_metrics.json','logs/storage_resume_2026_10_03/E428_KNOWN_TRAIN_CANARY_guard.json','logs/storage_resume_2026_10_03/E428_KNOWN_TRAIN_CANARY.log']
dump(p,dict(bound_utc=datetime.now(timezone.utc).isoformat(),bindings={z:sha(z) for z in paths},producer_worker_closed=True,binding_created_after_independent_auditor_started=True,concurrent_auditor_only_reads_producer_files=True,criteria_and_code_preregistered_before_inference=True,no_claim_binding_predates_audit_start=True));print(dict(completed_producer_files_bound=len(paths)))
