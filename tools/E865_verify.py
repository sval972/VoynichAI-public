from tools import E865_io as io,E865_contract as p
from tools.E865_item_verify import check_item
from tools.run_E865 import validate_batch

def check(out,raw):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');plan=io.read(out+'/plan.json');assets=plan['assets'];validate_batch(assets,out,raw);assert plan==dict(assets=assets,max_GETs=6,no_redirect_retry_substitution=True) and start['deadline_seconds']==720 and end['all_owned_children_ended'] and end['request_redirect_retry_substitution_archive_parse_install_model_native']==0
 indices=end['items'];assert indices==list(range(len(indices))) and 0<=len(indices)<=6 and end['unrequested']==list(range(len(indices),6))
 assert {x.name for x in io.local(out).iterdir() if x.is_dir()}=={f'{i:02}' for i in indices}
 checked=[];last=start['utc'];partial=False;refusal=False
 for i in indices:
  sub=out+f'/{i:02}';s=io.read(sub+'/start.json');e=io.read(sub+'/summary.json');assert s['parent_pid']==start['parent_pid'] and last<=s['utc']<=e['utc']<=end['utc'] and 0<s['deadline_seconds']<=120
  a=check_item(sub,raw+f'/{i:02}');checked.append(a);last=e['utc']
  if a['P0']!='PASS_SCOPED_PROVENANCE':partial=True;assert i==indices[-1]
  elif a['P1']!='VERIFIED_EXACT_WHEEL_BYTES':refusal=True;assert i==indices[-1]
 complete=not partial and (len(checked)==6 or refusal) and end['seconds']<=720
 assert complete==end['required_stages_complete']
 if complete:assert end['stop_reason']==('COMPLETE_SOURCE_REFUSAL' if refusal else 'ALL_SIX_READY')
 else:assert end['stop_reason']in ['PARTIAL_REQUIRED_ITEM_STAGE','DEADLINE']
 good=complete and len(checked)==6 and all(a['P1']=='VERIFIED_EXACT_WHEEL_BYTES' for a in checked)
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='SIX_EXACT_VERIFIED_WHEEL_BYTES' if good else 'NOT_READY',P2='ZIP_CONTENTS_CODE_LICENSE_RUNTIME_UNREVIEWED',P3='NO_PACKAGE_PARSE_INSTALL_MODEL_OR_NATIVE_ADMISSION',items=checked,actual_GETs_started=sum(a['actual_GETs_started'] for a in checked),native_hash_children_started=sum(a['native_hash_children_started'] for a in checked),entity_bytes=sum(a['precheck']['bytes'] for a in checked if a['precheck']is not None),unrequested=end['unrequested'],prediction_all_six_exact=good,all_owned_children_ended=True)
