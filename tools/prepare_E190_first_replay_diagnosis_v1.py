from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from datetime import datetime,timezone
p=Path('tools/verify_E190_pixel_geometry_learning.py');s=p.read_text(encoding='utf-8-sig');old="assert record==dict(round=n,index=i,arm=arm,row=row['id'],step=steps,loss=loss,unclipped_gradient_norm=norm);updates+=1"
new="""expected_record=dict(round=n,index=i,arm=arm,row=row['id'],step=steps,loss=loss,unclipped_gradient_norm=norm)
     if record!=expected_record:
      dump(Path('logs/research_continuation_to_5pct/E190_first_replay_discrepancy_v1.json'),dict(saved=record,replayed=expected_record,previous_equal_updates=updates,differences={k:[record[k],expected_record[k]] for k in record if record[k]!=expected_record[k]},original_verifier_sha256=sha('tools/verify_E190_pixel_geometry_learning.py')));print(record,expected_record,flush=True);raise AssertionError('Preserved exact replay discrepancy; no revised acceptance')
     updates+=1"""
assert old in s;s=s.replace(old,new);out=Path('tools/diagnose_E190_first_replay_discrepancy_v1.py');assert not out.exists();out.write_text(s,encoding='utf-8');dump(Path('logs/research_continuation_to_5pct/E190_failed_replay_preservation_v1.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),original_verifier_sha256=sha(p),original_guard_sha256=sha('logs/storage_resume_2026_10_03/E190_independent_GPU_learning_v1_guard.json'),original_log_sha256=sha('logs/storage_resume_2026_10_03/E190_independent_GPU_learning_v1.log'),original_acceptance_unpassed=True,diagnostic_script_sha256=sha(out)))
