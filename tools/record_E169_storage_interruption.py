from pathlib import Path
from datetime import datetime,timezone
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E169/v2');path=O/'final_outputs.jsonl';raw=path.read_bytes();complete=[];malformed=[]
for i,line in enumerate(raw.splitlines(),1):
 try:complete.append(json.loads(line.decode('utf-8')))
 except Exception as e:malformed.append(dict(line=i,bytes=len(line),error=repr(e)))
freeze=load(O/'final_model_freeze.json');assert freeze['completed_rounds']==600 and sha(freeze['model_path'])==freeze['model_sha256'];cp=load(O/'checkpoint_manifest.json');assert cp[-1]['round']==600 and cp[-1]['sha256']==freeze['model_sha256'];dump(O/'storage_interruption.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),status='stopped_storage_warning',training_completed_unique_rounds=600,saved_endpoint=freeze['model_path'],saved_endpoint_sha256=freeze['model_sha256'],saved_endpoint_steps_per_arm=38400,model_endpoint_hash_verified=True,source_and_prior_integrity_audit='logs/E169_IO_integrity_audit_v1.json',outputs_raw_path=path.as_posix(),outputs_raw_sha256=sha(path),complete_output_lines=len(complete),malformed_output_lines=malformed,planned_outputs=1376,training_replay_for_v2_completed=False,full_scientific_evaluation_completed=False,registered_predictions='not evaluated; partial inference must not be reported as complete results',process_stopped='Only E169 python PID9240 stopped after600roundcheckpoint; no active research helper remains.',no_source_or_model_bytes_replaced=True,reason='Windows System log repeated disk154 hardware IO and NTFS140 failed transaction-log flush on D:',source_events='logs/storage_diagnostics_2026_10_03/windows_storage_events.json',continuation_requires_user_storage_attention=True));print(load(O/'storage_interruption.json'))
