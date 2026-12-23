from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
freeze=read('data/metadata/E784_code_freeze.json')
for p in ['tools/run_E784_render_audit.py','tools/audit_E784_render.py','tools/audit_E784_final.py']:assert sha(p)==freeze['bindings'][p]
g=read('logs/storage_resume_2026_10_03/E784_render_audit_v1_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
failed=read('logs/E784_render_audit_supervisor.json');assert failed['returncode']==1 and 'FileNotFoundError' in failed['stderr'] and 'render_freeze.json' in failed['stderr']
assert not (R/'results/E784/v1/render_audit.json').exists() and not (R/'literature/notes/E784').exists()
render=read('results/E784/v1/render_freeze.json');assert render['returncode']==0 and render['child_ended'] and not render['timeout'] and len(render['files'])==10
text=(R/'tools/run_E784_render_audit.py').read_text();assert text.count('logs/E784_render_audit_supervisor.json')==1
wrapper=text.replace('logs/E784_render_audit_supervisor.json','logs/E784_render_audit_supervisor_v2.json')
with (R/'tools/run_E784_render_audit_v2.py').open('x',encoding='utf8') as f:f.write(wrapper)
text=(R/'tools/audit_E784_final.py').read_text()
replacements={"'render_audit_v1'":"'render_audit_v2'","status='PASS_SCOPED_MECHANICAL_RECORD'":"status='PASS_ADDITIVE_SCOPED_MECHANICAL_RECORD',P0='PARTIAL_EARLY_RENDER_AUDIT_ORDERING'","results/E784/v1/independent_audit.json":"results/E784/v1/independent_audit_v2.json"}
for old,new in replacements.items():assert text.count(old)==1;text=text.replace(old,new)
needle="    q=read('results/E784/v1/qualification.json');"
assert text.count(needle)==1
extra="""    add=read('data/metadata/E784_execution_addendum_v2.json')
    for p,h in add['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    early=read('logs/storage_resume_2026_10_03/E784_render_audit_v1_guard.json');assert early['worker_returncode']==1 and not early['storage_events'] and not early['stop_reason']
    assert add['before_views'] and add['scientific_gate_algorithm_unchanged'] and add['P0']=='PARTIAL_EARLY_RENDER_AUDIT_ORDERING'
"""
text=text.replace(needle,extra+needle)
with (R/'tools/audit_E784_final_v2.py').open('x',encoding='utf8') as f:f.write(text)
for p in ['tools/run_E784_render_audit_v2.py','tools/audit_E784_final_v2.py']:ast.parse((R/p).read_text(),filename=p)
paths=['experiments/E784_EXECUTION_ORDER_ADDENDUM_V2.md','tools/prepare_E784_execution_v2.py','tools/run_E784_render_audit_v2.py','tools/audit_E784_final_v2.py','tools/audit_E784_render.py','tools/audit_E784_final.py','logs/E784_render_audit_supervisor.json','logs/storage_resume_2026_10_03/E784_render_audit_v1.log','logs/storage_resume_2026_10_03/E784_render_audit_v1_guard.json','results/E784/v1/render_freeze.json','logs/storage_resume_2026_10_03/E784_render_v1_guard.json']
v=dict(utc=datetime.now(timezone.utc).isoformat(),before_views=True,source_PDF_already_acquired=True,pixels_already_rendered=True,scientific_gate_algorithm_unchanged=True,original_final_checker_unrun=True,original_failed_records_preserved=True,P0='PARTIAL_EARLY_RENDER_AUDIT_ORDERING',derivation_replacements=replacements,AST_pass=True,bindings={p:sha(p) for p in paths})
with (R/'data/metadata/E784_execution_addendum_v2.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print('Additive before-view execution amendment frozen; unchanged geometry algorithm, original failed order remains P0PARTIAL')
