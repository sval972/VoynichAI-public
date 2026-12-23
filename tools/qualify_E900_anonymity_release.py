from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.E900_contract import profile
from tools.E900_reader import text
from tools.E856_release_gate_contract import validate
B='results/E900/v1';cfg=read('data/metadata/E900_worker_runtime_profile.json');old=read('data/metadata/E893_preregistration.json');fields=['ordered_canonical_sites','profiles','primary_imports','assets','model_name','create_model_kwargs','safe_load_kwargs','strict_load_kwargs','expected_architecture','producer_CPU_seed','reference_CPU_seed','weight_source','platform_source_SHA256','expected_API_observation_SHA256'];assert all(cfg.get(k)==old.get(k)for k in fields);profile(cfg)
joined='\n'.join([json.dumps(cfg),json.dumps(read('data/metadata/E900_current_inventory.json'))]+[json.dumps(read('data/metadata/E900_'+r+'_input_plan.json'))for r in ['producer','reference']]).casefold()
for item in old['design']['items']:
 heading=item['candidate_prompt'].removeprefix('a botanical illustration of ')
 assert heading.casefold()not in joined and item['candidate_prompt'].casefold()not in joined and heading.split('.')[0].casefold()not in joined
for source in read('data/metadata/E900_preregistration.json')['sources']:
 assert source['embedding_path'].casefold()not in joined and source['original_receipt_path'].casefold()not in joined
for p,h in cfg['allowed_tool_files'].items():assert sha(p)==h,p
good=dict(freeze_exists=True,freeze_guard_returncode=0,freeze_guard_storage_events=[],freeze_guard_stop_reason=None,freeze_sha256='a'*64,committed_freeze_sha256='a'*64,all_bindings_and_module_identities_verified=True,freeze_guard_finished_before_gate=True,run_absent=True,permit_absent=True);validate(good);count=1
for key,value in [('freeze_exists',False),('freeze_guard_returncode',1),('freeze_guard_storage_events',['OWNED']),('freeze_guard_stop_reason','OWNED'),('committed_freeze_sha256','b'*64),('all_bindings_and_module_identities_verified',False),('freeze_guard_finished_before_gate',False),('run_absent',False),('permit_absent',False)]:
 q=copy.deepcopy(good);q[key]=value
 try:validate(q)
 except (AssertionError,ValueError):pass
 else:raise AssertionError(('bad release admitted',key))
 count+=1
role=dict(role='producer',valid=False,gates={str(i):False for i in range(20)},state_valid=False,adapter_valid=False,software=None,diagnostic={'type':'ValueError','stage':'FROZEN_STAGE','code':'ANONYMOUS_FEATURE_REPLAY_REFUSED','raw_message_omitted':True},checker_refusal_type='ValueError',comparison={'row_bit_identities':[False]*8,'diagnostic_F64_maxabs':1e-300,'canonical_SHA256':'a'*64,'baseline_SHA256':'b'*64});a=dict(P0='PASS_SCOPED_PROVENANCE',P1='NOT_READY',evaluation=dict(technical_ready=False,prediction_all16_vectors_bitwise_identical=None,role_checks=[role,{**role,'role':'reference'}],all_owned_children_ended=True,original_missing_paths=[]));s=text(a);assert len(s)<16000 and 'image_features.f32'not in s
write(B+'/qualification_anonymity_release.json',dict(utc=now(),status='PASS',original_E893_execution_profile_fields_equal=fields,no_task_headings_receipts_or_baselines_in_worker_metadata=True,exact_admitted_tool_files=len(cfg['allowed_tool_files']),all_tool_hashes_current=True,release_gate_cases=count,worst_projection_scalars=len(s),new_typing_refusal_has_bounded_exception_type_no_raw_values=True,no_actual_weight_or_ViT_or_source_feature_use=True))
print('E900 execution-profile equivalence/anonymity/committed-release negative gates/projection qualification PASS')
