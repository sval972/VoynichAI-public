from pathlib import Path
import sys,copy,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1096_technical_preservation import check,validate
assert check();n=read('data/metadata/E1096_checkpoint_extension_changes.json');assert sha(n['unchanged_prior'])==n['unchanged_prior_SHA256'];t=(R/n['unchanged_prior']).read_text()
for e in n['edits']:assert t.count(e['old'])==e['count'];t=t.replace(e['old'],e['new'])
assert t==(R/'tools/checkpoint_selected_scopes_target1_v54_stream.py').read_text()
assert (R/'tools/checkpoint_selected_scopes_target1_v55_stream.py').read_text()==(R/'tools/checkpoint_selected_scopes_target1_v53_stream.py').read_text().replace('v52_stream','v54_stream')
w=(R/'tools/checkpoint_next_closed_scope_OP_v33.py').read_text();a=n['wrapper_added_qualification'];assert w.count(a)==1 and w.replace(a,'')==(R/'tools/checkpoint_next_closed_scope_OP_v32.py').read_text().replace('v53_stream','v55_stream')
p=read('data/metadata/E1096_owned_context_stop.json');assert p['owned_disposition_checks']==14;assert validate(p,[False],True);cases=1
for key,value in [('primary',True),('is_original_P0_partial',True),('source_GET_calls',True),('source_GET_calls',1),('actual_context_invocations',True),('source_entity_bytes',1),('source_views',1),('all_owned_children_ended',1),('no_actual_flow_repeat',False),('no_denied_runtime_file_access',False),('original_round_trip_cause','PROVEN')]:
    z=copy.deepcopy(p);z[key]=value
    try:validate(z,[False],True);accepted=True
    except Exception:accepted=False
    assert not accepted;cases+=1
ext=read('logs/resume_20261023_checkpoint308_E1096_technical_extension.json');assert ext['closed_scopes']==392 and ext['original_P0_partials']==31 and len(ext['separate_complete_technical_nonpasses'])==6
paths=['tools/checkpoint_selected_scopes_target1_v54_stream.py','tools/checkpoint_selected_scopes_target1_v55_stream.py','tools/checkpoint_next_closed_scope_OP_v33.py','tools/E1096_technical_preservation.py','tools/build_E1096_checkpoint_extension_OP.py','tools/qualify_E1096_checkpoint_extension_OP.py','data/metadata/E1096_checkpoint_extension_changes.json','logs/resume_20261023_checkpoint308_E1096_technical_extension.json']
for x in paths:
    if x.endswith('.py'):ast.parse((R/x).read_text())
write('data/metadata/E1096_checkpoint_extension_qualification.json',dict(utc=now(),status='PASS',exact_additive_transformations_checked=True,owned_typed_disposition_cases=cases,scientific_closure_and_partial_counts_unchanged=True,all_old_runtime_partial_no_body_guards_retained=True,no_source_or_runtime_file_read=True,bindings={x:sha(x) for x in paths}))
print('E1096 extension exact additive transform/typed dispositions PASS; old guards preserved.')
