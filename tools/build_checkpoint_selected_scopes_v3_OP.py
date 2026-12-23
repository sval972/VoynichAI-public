from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R/'tools/checkpoint_selected_scopes_v2.py';s=p.read_text(encoding='utf8')
changes=[("len(prior['protocol_guard_exceptions'])==12","len(prior['protocol_guard_exceptions'])in [12,13]"),
("checked={};runtime={};new=[]","checked={};runtime={};new=[];exceptions=dict(prior['protocol_guard_exceptions'])"),
("a=read(f'results/{scope}/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE';verify(a['bindings']);mp=", "a=read('data/metadata/E870_process_partial.json' if scope=='E870' else f'results/{scope}/v1/independent_audit.json');assert a['P0']==('PARTIAL_REQUIRED_RUNTIME_STAGE_PREIMPORT_GATE' if scope=='E870' else 'PASS_SCOPED_PROVENANCE');verify(a['bindings']);mp="),
("for f in read(f'data/metadata/{scope}_code_freeze.json')['runtime_files']:","if scope=='E870':\n   assert scope not in exceptions;exceptions[scope]=a['P0'];assert all(not (R/p).exists() for p in a['original_runtime_missing_paths'])\n  for f in read('data/metadata/E870_inventory_code_freeze.json' if scope=='E870' else f'data/metadata/{scope}_code_freeze.json')['runtime_files']:"),
("for tag in ['OP_'+scope+'_final_v1','OP_'+scope+'_seal_v1']:","for tag in [('OP_E870_inventory_final_v1' if scope=='E870' else 'OP_'+scope+'_final_v1'),'OP_'+scope+'_seal_v1']:"),
("closed=len(older)+len(new);assert", "closed=len(older)+len(new);partial_count=len(exceptions);assert partial_count==13 and exceptions['E870']=='PARTIAL_REQUIRED_RUNTIME_STAGE_PREIMPORT_GATE';assert"),
("/12originalP0partials(11historicalsource-stage+E855pre-sourcepipeline).", "/{partial_count}originalP0partials(11historicalsource-stage+E855pre-sourcepipeline+E870preimportgate)."),
("protocol_guard_exceptions=prior['protocol_guard_exceptions'],additional_actual_P0_partials=0", "protocol_guard_exceptions=exceptions,additional_actual_P0_partials=len(exceptions)-len(prior['protocol_guard_exceptions'])"),
("new_pre_source_original_pipeline_P0_partials=1,total_original_P0_partial_scopes=12", "new_pre_source_original_pipeline_P0_partials=partial_count-11,total_original_P0_partial_scopes=partial_count")]
for old,new in changes:
 assert s.count(old)==1,old;s=s.replace(old,new,1)
compile(s,'checkpoint_selected_scopes_v3.py','exec');(R/'tools/checkpoint_selected_scopes_v3.py').open('x',encoding='utf8').write(s)
print('Created additive checkpoint v3; preserves v2 and adds explicit E870 partial/absent-original handling')
