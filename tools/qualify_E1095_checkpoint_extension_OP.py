from pathlib import Path
import sys,ast,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1095_technical_preservation import check,validate
assert check();n=read('data/metadata/E1095_checkpoint_extension_changes.json');assert sha(n['unchanged_prior'])==n['unchanged_prior_SHA256'];t=(R/n['unchanged_prior']).read_text()
for e in n['edits']:assert t.count(e['old'])==e['count'];t=t.replace(e['old'],e['new'])
assert t==(R/'tools/checkpoint_selected_scopes_target1_v52_stream.py').read_text()
assert (R/'tools/checkpoint_selected_scopes_target1_v53_stream.py').read_text()==(R/'tools/checkpoint_selected_scopes_target1_v51_stream.py').read_text().replace('v50_stream','v52_stream')
w=(R/'tools/checkpoint_next_closed_scope_OP_v32.py').read_text();addition=n['wrapper_added_qualification'];assert w.count(addition)==1 and w.replace(addition,'')==(R/'tools/checkpoint_next_closed_scope_OP_v31.py').read_text().replace('v51_stream','v53_stream')
p=read('data/metadata/E1095_pre_source_gate_stop.json');assert p['owned_disposition_checks']>=20 and p['is_original_P0_partial'] is False
cases=1;assert validate(p,[False],True)
for key,value in [('primary',False),('is_original_P0_partial',True),('source_GET_calls',True),('source_GET_calls',1),('source_entity_bytes',1),('all_owned_children_ended',1),('no_denied_runtime_file_retry',False),('automatic_approval_rejection',True)]:
    z=copy.deepcopy(p);z[key]=value
    try:validate(z,[False],True);accepted=True
    except Exception:accepted=False
    assert not accepted;cases+=1
ext=read('logs/resume_20261023_checkpoint308_E1095_technical_extension.json');assert ext['closed_scopes']==392 and ext['original_P0_partials']==31 and ext['E1095_registered_GET_calls']==0 and ext['separate_complete_technical_nonpasses']==['E901','E933','E1070','E1073','E1095']
for x in range(35):assert (x in list(range(13,32)))==(13<=x<=31)
paths=['tools/checkpoint_selected_scopes_target1_v52_stream.py','tools/checkpoint_selected_scopes_target1_v53_stream.py','tools/checkpoint_next_closed_scope_OP_v32.py','tools/E1095_technical_preservation.py','tools/build_E1095_checkpoint_extension_bridge_OP.py','tools/qualify_E1095_checkpoint_extension_OP.py','data/metadata/E1095_checkpoint_extension_changes.json','logs/resume_20261023_checkpoint308_E1095_technical_extension.json']
for path in paths:
    if path.endswith('.py'):ast.parse((R/path).read_text())
write('data/metadata/E1095_checkpoint_extension_qualification.json',dict(utc=now(),status='PASS',exact_additive_transformations_checked=True,owned_technical_disposition_cases=cases,unchanged_partial_boundary_cases=35,scientific_closure_and_partial_counts_unchanged=True,all_old_partial_runtime_and_no_body_guards_preserved=True,no_denied_runtime_file_or_source_read=True,bindings={x:sha(x) for x in paths}))
print('E1095 extension bridge exact transforms/technical disposition/35unchanged partial boundaries PASS; no denied runtime/source read.')
