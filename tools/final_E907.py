from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E907_io import read,write,sha,now,permit,guard,REG,FREEZE,BASE,RAW,local
permit();guard('OP_E907_pipeline_v1');f=read(FREEZE);p=read(BASE+'/pipeline.json')
assert p['all_owned_children_ended']
bindings={**f['bindings'],FREEZE:sha(FREEZE),BASE+'/pipeline.json':sha(BASE+'/pipeline.json')}
for root in [local(BASE+'/run'),local(RAW)]:
 if root.exists():
  for path in root.rglob('*'):
   if path.is_file():bindings[path.relative_to(R).as_posix()]=sha(path.relative_to(R))
missing=[]
for i in p['started_asset_indices']:
 if not local(BASE+'/run/asset'+str(i)+'/acquisition.json').exists():missing.append('asset'+str(i)+'/acquisition.json')
if p['request_stage_complete']:
 missing +=[s for s in ['byte_check_input.json','producer.json','reference.json']if not local(BASE+'/run/'+s).exists()]
actors_ready=all(a['returncode']==0 and not a['timed_out']and a['reaped']for a in p['actors'])
common=dict(utc=now(),bindings=bindings,all_owned_children_ended=True,
 no_book_image_model_or_native_admission=True,no_asset_content_interpreted_or_viewed=True,
 scope='EXACT_ASSET_BYTES_ONLY',derivative_PDF_and_original_XML_lineage_preserved=True)
if missing or not actors_ready or not p['request_stage_complete']:
 result=dict(**common,P0='PARTIAL_REQUIRED_ASSET_STAGE_OR_DEADLINE',P1='UNASSESSED',prediction_pass=None,
  missing_original_receipts=missing,metadata=None,actual_wire_GET_count=None,actual_network_bytes_received=None)
else:
 x=read(BASE+'/run/byte_check_input.json');a,b=[read(BASE+'/run/'+role+'.json')for role in ['producer','reference']]
 expected=read(REG)['assets'];indices=p['started_asset_indices']
 expected_actors=[dict(script='tools/E907_request.py',args=[str(i)])for i in indices]+[
  dict(script='tools/E907_byte_worker.py',args=[role,BASE+'/run/byte_check_input.json',BASE+'/run/'+role+'.json'])for role in ['producer','reference']]
 checks=dict(exact_expected=x['expected']==expected,valid_start_order=indices in [[0],[0,1]],
  exact_actor_sequence=[dict(script=t['script'],args=t['args'])for t in p['actors']]==expected_actors,
  exact_receipts=all(x['receipts'][i]==(read(BASE+'/run/asset'+str(i)+'/acquisition.json')if i in indices else None)for i in [0,1]),
  reference_and_producer_distinct=a['role']=='producer'and b['role']=='reference',
  both_independent_ledgers=a['status']==b['status']=='BYTE_LEDGER'and a['records']==b['records'],
  no_contradictory_positive_receipts=a['records']is not None and all(x['receipts'][i]is None or x['receipts'][i]['success']is not True or a['records'][i]['admitted']for i in [0,1]))
 ready=all(checks.values());records=a['records']if ready else None
 positive=ready and all(t['admitted']for t in records)
 complete=ready and all(t['transport_ready']for t in records)
 result=dict(**common,P0='PASS_SCOPED_PROVENANCE'if ready else'NOT_READY_TECHNICAL_GATE',
  P1='BOTH_ASSET_BYTES_VERIFIED'if positive else'NOT_READY_ASSET_BYTES',
  prediction_pass=True if positive else(False if complete else None),gates=checks,
  metadata=dict(records=records,not_started_asset_indices=p['not_started_asset_indices'],
   canonical_asset_URLs=[t['URL']for t in expected],
   caller_attempts_recorded=[x['receipts'][i]['attempts_recorded']if x['receipts'][i]is not None else 0 for i in [0,1]],
   no_wire_GET_or_external_checksum_oracle_claim=True,
   raw_payloads_local_hash_bound_not_clone_availability=True)if ready else None)
write(BASE+'/independent_audit.json',result)
print('E907 original independent byte final retained; no body/header/Location displayed.')
