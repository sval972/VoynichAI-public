from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
failed=read('logs/storage_resume_2026_10_03/OP_E994_qualification_v1_guard.json');assert failed['worker_returncode']==1 and not failed['stop_reason']and failed['storage_events']==[]
t=read('results/E994/v1/audit_terminal.json');assert t['returncode']!=0 and t['child_ended']and not t['timeout']
assert not(R/'results/E994/v1/independent_audit.json').exists()and not(R/'papers/component_cipher_controls/v0.17/readiness_audited.md').exists()
folder=R/'results/E994/v1/audit_v2_preparation';folder.mkdir(exist_ok=False)
def contains(text,phrase):return ' '.join(phrase.lower().split())in' '.join(text.lower().split())
positive=[('not\nindependent new confirmation','not independent new confirmation'),('NOT  independent\tnew confirmation','not independent new confirmation')]
negative=[('independent new confirmation','not independent new confirmation'),('not new independent confirmation','not independent new confirmation'),('not dependent new confirmation','not independent new confirmation')]
assert all(contains(*x)for x in positive)and all(not contains(*x)for x in negative)
write('results/E994/v1/audit_v2_preparation/whitespace_qualification.json',dict(status='PASS',positive_cases=positive,negative_cases=negative,ordered_phrase_and_negation_preserved=True,omission_check_not_semantic_truth=True))
original=(R/'tools/audit_E994.py').read_text();text=original.replace('from tools import E994_io as io','from tools import E994_io_v2 as io').replace('assert phrase.lower()in text.lower(),phrase',"assert ' '.join(phrase.lower().split())in' '.join(text.lower().split()),phrase").replace("all_complete=True,inherited_claims=", "all_complete=True,audit_edition=2,original_failed_audit_preserved=True,shared_planned_final_and_readiness_produced_only_by_v2=True,inherited_claims=");ast.parse(text);(R/'tools/audit_E994_v2.py').open('xb').write(text.encode())
close=(R/'tools/close_E994.py').read_text().replace('from tools import E994_io as io','from tools import E994_io_v2 as io').replace('OP_E994_qualification_v1','OP_E994_final_v1').replace("('audit','qualification','independent_audit.json')","('audit_v2','final','independent_audit.json')")
close=close.replace("extra=[archive]+", "extra=['logs/storage_resume_2026_10_03/OP_E994_qualification_v1.log','logs/storage_resume_2026_10_03/OP_E994_qualification_v1_guard.json','logs/storage_resume_2026_10_03/OP_E994_audit_v2_preparation_v1.log','logs/storage_resume_2026_10_03/OP_E994_audit_v2_preparation_v1_guard.json']+[archive]+")
close=close.replace("'OP_E994_final_v1']:","'OP_E994_final_v1','OP_E994_authorize_call_v1']:")
close=close.replace('No publication, contact, push, cloud, install or usage-reset redemption occurred.', 'Original qualificationv1 remains FAILED: its omission check missed a wrapped phrase. Separate auditv2normalizes whitespace only; source checks and manuscript bytes are unchanged. Shared final/readiness paths were absent at that failure and are produced only by v2. Both manifests/original frozen release and failure receipts are preserved. No publication, contact, push, cloud, install or usage-reset redemption occurred.')
close=close.replace('successful_registration_edition=2,all_owned_children_ended=True','successful_registration_edition=2,successful_audit_edition=2,original_qualification_v1_failed_preserved=True,all_owned_children_ended=True');ast.parse(close);(R/'tools/close_E994_v2.py').open('xb').write(close.encode())
manifest='data/metadata/E994_stage_manifest.json';raw=(R/manifest).read_bytes();archive='results/E994/v1/audit_v2_preparation/original_stage_manifest.json';(R/archive).open('xb').write(raw);old=read(manifest);rows=[]
for entry in old['stages']:
 if entry['phase']=='closure':rows.append(dict(phase='closure',script='tools/close_E994_v2.py',script_sha256=sha('tools/close_E994_v2.py'),guard_tag='OP_E994_closure_v2',version=2))
 else:rows.append(entry)
for phase,script,tag in [('authorize','authorize_E994_call.py','authorize_call'),('final','final_E994.py','final')]:rows.append(dict(phase=phase,script='tools/'+script,script_sha256=sha('tools/'+script),guard_tag='OP_E994_'+tag+'_v1',version=1))
updated=dict(old,stages=rows)
for phase in ['authorize','final','closure']:assert A(updated,phase,R)==B(updated,phase,R)
# Exact old bytes retained above; this is an explicit successor manifest, not a replacement source/version.
import json
(R/manifest).write_bytes((json.dumps(updated,indent=2,ensure_ascii=True)+'\n').encode())
previous=read('data/metadata/E994_code_freeze.json');paths={p for p in previous['bindings']if p!=manifest};paths.update([archive,manifest,'data/metadata/E994_code_freeze.json','experiments/E994_AUDIT_V2_WHITESPACE_AMENDMENT.md','results/E994/v1/audit_v2_preparation/whitespace_qualification.json','tools/E994_io_v2.py','tools/audit_E994_v2.py','tools/authorize_E994_call.py','tools/final_E994.py','tools/close_E994_v2.py','tools/prepare_E994_audit_v2_OP.py','results/E994/v1/audit_terminal.json','results/E994/v1/audit_stderr.bin','results/E994/v1/audit_stdout.bin','logs/storage_resume_2026_10_03/OP_E994_qualification_v1_guard.json','logs/storage_resume_2026_10_03/OP_E994_qualification_v1.log'])
paths.update(p.relative_to(R).as_posix()for p in(R/'papers/component_cipher_controls/v0.17').iterdir()if p.is_file());paths.update('results/E994/v1/'+name for name in ['claims.json','new_claims.json','ledger_bound_before_prose.json','build_summary.json'])
for p in paths:
 if p.startswith('tools/')and p.endswith('.py'):ast.parse((R/p).read_bytes().decode())
write('data/metadata/E994_audit_code_freeze_v2.json',dict(utc=now(),original_stage_manifest_archive=archive,original_stage_manifest_SHA256=hashlib.sha256(raw).hexdigest(),original_failed_qualification_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E994_qualification_v1_guard.json'),original_source_values_manuscript_and_code_freeze_unchanged=True,successor_manifest_SHA256=sha(manifest),runtime_files=[dict(path=str(Path(sys._base_executable).resolve()),sha256=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest())],bindings={p:sha(p)for p in sorted(paths)}))
print('E994 separately frozen whitespace-aware auditv2and successor manifest prepared; original failed qualification preserved.')
