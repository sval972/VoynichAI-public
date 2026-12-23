from pathlib import Path
import hashlib
from tools import E861_io as io
from tools.E861_reference import calculations,compare
from tools.E861_fixtures import origins
from tools.run_E861 import command
from tools.LR154_verify import process

def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_sha256']==io.sha(source) and end['all_owned_children_ended'] and end['install_network_openclip_weights_model_native']==0;last=start['utc'];seen=[];records=[];complete=True;synthetic=io.synthetic(out)
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,command(mode,source,stem+'.json'),start['parent_pid'],120,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  assert end['result_hashes'][mode]==io.sha(stem+'.json')
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_sha256']==io.sha(source) and type(r['ready'])is bool and (r['value']is not None)==r['ready'] and r['SYNTHETIC_SOURCE_FREE_STAGE']==synthetic and r['no_install_network_openclip_weights_model_or_native'];records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=300;assert end['complete']==complete
 result=None;diagnostic=None
 if complete and records[1]['ready']:
  assert records[1]['value']==calculations(io.read(source))
  if records[0]['ready']:
   value=records[0]['value'];assert bool(value.get('SYNTHETIC_SOURCE_FREE_RECEIPT_NOT_TORCH'))==synthetic
   try:result=compare(value,records[1]['value'],io.read(source),io.read(io.REG)['expected_versions'],origins(io.read(io.REG),io.R))
   except ValueError as e:diagnostic=str(e)
   if not synthetic:
    assert value['selected_payload_module_matches']>=4
    inventory=io.read(io.BASE+'/payload_inventory_v3/inventory.json');expected={r['path']:r['SHA256'] for p in inventory['profiles'] for r in p['payloads']};count=0
    for item in value['loaded_module_files']:
     assert hashlib.sha256(Path(item['path']).read_bytes()).hexdigest()==item['SHA256']
     if item['selected_four_distribution_inventory_match']:assert expected[item['path']]==item['SHA256'];count+=1
    assert count==value['selected_payload_module_matches']
 ready=result is not None and result['passed']
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='SELECTED_CPU_NUMERICS_PASS' if ready else 'NOT_READY',P2='SELECTED_SYNTHETIC_OPERATIONS_ONLY_NOT_FULL_DEPENDENCY_COMPATIBILITY',P3='NO_OPENCLIP_WEIGHT_MODEL_OR_NATIVE_ADMISSION',numeric_checks=result,numeric_diagnostic=diagnostic,original_records=records,all_owned_children_ended=True)
