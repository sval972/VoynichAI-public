from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1053_partial_preservation import validate,check
from tools.E1053_io import write,sha,now
p=dict(P0='PARTIAL_ORIGINAL_AGGREGATE_DELIVERY_TRUNCATED',is_original_P0_partial=True,additional_original_P0_partial=True,prediction_pass=None,network_calls=0,source_prose_human_views=0,actual_metadata_actors_started=2,all_owned_children_ended=True,normal_reading_return_and_closure_not_backfilled=True,original_intent_consumed_TRUNCATED=True,no_replay_or_result_mining=True)
a=dict(P0='PASS_SCOPED_PROVENANCE',all_owned_children_ended=True);r=dict(exit_code=0,output='x'*719);raw=b'x'*719;i=dict(bytes=719)
assert validate(p,a,r,raw,i,[False],True)
cases=1
for k in p:
 q=copy.deepcopy(p);q[k]=False if p[k]is True else 'INVALID'
 try:validate(q,a,r,raw,i,[False],True)
 except (AssertionError,TypeError,KeyError):cases+=1
 else:raise AssertionError('accepted partial mutation '+k)
for rr,bb,ii,mm,hh in [(dict(exit_code=1,output=r['output']),raw,i,[False],True),(dict(exit_code=0,session_id=1,output=r['output']),raw,i,[False],True),(r,b'x'*718,i,[False],True),(r,raw,dict(bytes=718),[False],True),(r,raw,i,[True],True),(r,raw,i,[],True),(r,raw,i,[False],False)]:
 try:validate(p,a,rr,bb,ii,mm,hh)
 except AssertionError:cases+=1
 else:raise AssertionError('accepted bad preservation')
assert check()
paths=['tools/E1053_partial_preservation.py','tools/checkpoint_selected_scopes_target1_v38_stream.py','tools/checkpoint_selected_scopes_target1_v39_stream.py','tools/checkpoint_next_closed_scope_OP_v25.py']
write('data/metadata/E1053_partial_checkpoint_qualification.json',dict(utc=now(),status='PASS',owned_cases=cases,bindings={p:sha(p)for p in paths},no_aggregate_replay=True,no_source_or_projection_scientific_fields_emitted=True))
print('E1053 additive partial preservation qualification PASS; no finding emitted.')
