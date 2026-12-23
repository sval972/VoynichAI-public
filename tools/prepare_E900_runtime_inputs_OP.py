from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.E888_io import inventory
from tools.E900_contract import profile,plan
from tools.E900_tool_graph import discover
r=read('data/metadata/E900_preregistration.json')
for p,h in {**r['bindings'],**r['source_bindings']}.items():assert sha(p)==h,p
assert not local('results/E900/v1/anonymous_inputs').exists()and not local('data/metadata/E900_worker_runtime_profile.json').exists()
original=read('data/metadata/E888_preregistration.json');cfg=copy.deepcopy(original)
drop=[k for k in cfg if k in ['bindings','utc','protocol_path','total_original_P0_partials','final_timeout','new_output_cache_cap','reference_worker_timeout','runtime_worker_timeout','summary_scalar_cap','total_deadline']or k.startswith(('before_','no_','not_','prediction_','qualification_','analytic_counts_'))]
for k in drop:cfg.pop(k)
cfg.update(expected_model_schema_SHA256=r['expected_model_schema_SHA256'],expected_model_tensor_table_SHA256=r['expected_model_tensor_table_SHA256'])
tools=discover(R,['tools.E900_worker','tools.E900_runtime','tools.E900_encode','tools.E900_contract']);cfg['allowed_tool_files']={p:sha(p)for p in tools};assert all(not Path(p).name.startswith(('register_','prepare_','freeze_','close_','qualify_'))for p in tools)
actual_design=read('data/metadata/E893_preregistration.json')['design'];forbidden=[]
for x in actual_design['items']:
 full=x['candidate_prompt'];heading=full.removeprefix('a botanical illustration of ');forbidden +=[full.casefold(),heading.casefold(),heading.split('.')[0].casefold()]
for p in tools:
 text=local(p).read_bytes().decode('utf8').casefold();assert not any(s and s in text for s in forbidden),p
profile(cfg);write('data/metadata/E900_worker_runtime_profile.json',cfg);inv=inventory();assert len(inv['unique_files'])==original['combined_index_count'];write('data/metadata/E900_current_inventory.json',inv)
private=[]
for source in r['sources']:
 role=source['role'];order=r['orders'][role];d=local('results/E900/v1/anonymous_inputs/'+role);d.mkdir(parents=True,exist_ok=False);items=[]
 for slot,oldrow in enumerate(order):
  old=source['tensors'][oldrow];assert old['original_row']==oldrow;src=local(old['path']);dst=d/('slot_'+str(slot).zfill(2)+'.f32');dst.open('xb').write(src.read_bytes());p=dst.relative_to(R).as_posix();assert sha(p)==old['SHA256'];items.append(dict(slot=slot,path=p,bytes=old['bytes'],SHA256=old['SHA256']));private.append(dict(role=role,slot=slot,original_row=oldrow,opaque_path=p,original_path=old['path'],SHA256=old['SHA256']))
 v=dict(role=role,items=items);plan(v,role,R);assert not any(s and s in json.dumps(v).casefold()for s in forbidden);write('data/metadata/E900_'+role+'_input_plan.json',v)
write('data/metadata/E900_parent_correspondence.json',dict(utc=now(),rows=private,not_supplied_to_model_workers=True,no_class_headings_or_baseline_vectors_in_opaque_plans=True))
write('data/metadata/E900_runtime_derivation.json',dict(utc=now(),original_profile_path='data/metadata/E888_preregistration.json',original_profile_SHA256=sha('data/metadata/E888_preregistration.json'),dropped_only_old_documentary_scope_and_operational_fields=drop,all_remaining_original_values_unchanged=all(cfg[k]==v for k,v in original.items()if k not in drop),added_fields=['expected_model_schema_SHA256','expected_model_tensor_table_SHA256','allowed_tool_files'],new_profile_SHA256=sha('data/metadata/E900_worker_runtime_profile.json'),exact_tool_code_files=len(tools),all_full_source_headings_absent_from_admitted_tool_code=True,combined_inventory_rows=len(inv['unique_files']),new_inventory_SHA256=sha('data/metadata/E900_current_inventory.json'),opaque_input_count=16,opaque_input_bytes=16*602112,before_real_model_or_feature_replay=True,no_old_feature_decode_or_source_image_view=True))
print(json.dumps(dict(status='RUNTIME_METADATA_AND_OPAQUE_INPUTS_PREPARED',exact_tool_files=len(tools),opaque_inputs=16,weight_or_ViT_loads=0,source_image_views=0)))
