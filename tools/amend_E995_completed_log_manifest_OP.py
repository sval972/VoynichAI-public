from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
source='results/E995/report_artifact_manifest.json';m=read(source);log='logs/storage_resume_2026_10_03/OP_E995_partial_closure_v1.log';gp=log.replace('.log','_guard.json');g=read(gp)
assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events']
assert m['hashes'][log]=='e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
for p,h in m['hashes'].items():
 if p!=log:assert sha(p)==h,p
for p,h in m['frozen_input_hash_checks'].items():assert sha(p)==h,p
note='data/metadata/E995_completed_log_manifest_note.json'
write(note,dict(utc=now(),reason='Partial sealer glob included its own live empty stdout log before printing sealed_paths; original manifest retained, successor binds terminal log bytes',original_manifest=source,original_manifest_SHA256=sha(source),only_original_mismatching_binding=log,original_empty_stream_SHA256=m['hashes'][log],complete_log_SHA256=sha(log),complete_log_guard_SHA256=sha(gp),no_original_log_or_manifest_rewrite=True,no_scientific_source_execution_or_original_final_backfill=True))
v=copy.deepcopy(m);v['created_utc']=now();v['original_manifest']=dict(path=source,SHA256=sha(source));v['hashes'][log]=sha(log)
for p in [source,note,gp]:v['hashes'][p]=sha(p);v['tracked_artifact_paths'].append(p)
v['tracked_artifact_paths']=sorted(set(v['tracked_artifact_paths']));write('results/E995/report_artifact_manifest_v2.json',v)
s=(R/'tools/checkpoint_selected_scopes_target1_v33_stream.py').read_text();old="mp=f'results/{scope}/report_artifact_manifest_v3.json' if scope=='E877' else f'results/{scope}/report_artifact_manifest.json'";assert old in s;s=s.replace(old,"mp='results/E995/report_artifact_manifest_v2.json'if scope=='E995'else f'results/{scope}/report_artifact_manifest_v3.json' if scope=='E877' else f'results/{scope}/report_artifact_manifest.json'")
(R/'tools/checkpoint_selected_scopes_target1_v34_stream.py').open('xb').write(s.encode())
w=(R/'tools/checkpoint_next_closed_scope_OP_v20.py').read_text().replace('checkpoint_selected_scopes_target1_v33_stream','checkpoint_selected_scopes_target1_v34_stream');(R/'tools/checkpoint_next_closed_scope_OP_v21.py').open('xb').write(w.encode())
fixed="from pathlib import Path\nimport sys,runpy\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nsys.argv=['checkpoint_next_closed_scope_OP_v21.py','E995','211','73']\nrunpy.run_path(str(R/'tools/checkpoint_next_closed_scope_OP_v21.py'),run_name='__main__')\n";(R/'tools/checkpoint211_E995_v2_OP.py').open('xb').write(fixed.encode())
print('E995 original self-log binding defect retained; successor manifest binds completed log, all other original artifacts verified unchanged.')
