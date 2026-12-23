from tools import E865_io as io,E865_reference as q,E865_contract as p
from tools.LR154_verify import process
def check_item(out,raw):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');asset=p.plan(io.read(out+'/plan.json'),out,raw);assert end['all_owned_children_ended'] and end['max_GETs']==1 and end['redirects_retries_ZIP_parse_code_install_model_native']==0;seen=[];last=start['utc'];complete=False;pre=None;native=None;result=None
 if io.local(out+'/network_00_launch.json').exists():
  l,s=process(out+'/network_00',[io.WORKER,'-X','utf8','tools/E865_request.py',out,raw],start['parent_pid'],90,last,end['utc']);seen.append('network_00');last=s['utc']
  if s['returncode']==0 and not s['timeout'] and io.local(out+'/receipt_00.json').is_file():
   r,b=q.retained(out,raw,asset);n=io.read(out+'/network_00_start.json');assert n['pid']==s['child_pid'] and n['parent_pid']==start['parent_pid'] and n['url']==asset['URL'] and n['request_attempts']==1 and l['utc']<=n['utc']<=r['utc']<=r['finished_utc']<=s['utc'];v=io.read(out+'/producer_bytecheck.json');pre=q.precheck(r,b,asset);assert v['value']==pre and s['utc']<=v['utc']<=end['utc'];last=v['utc'];complete=True
   if pre['eligible_for_native']:
    complete=False
    if io.local(out+'/native_SHA256_launch.json').exists():
     l,t=process(out+'/native_SHA256',[q.CERTUTIL,'-hashfile',str(io.local(raw+'/00_entity.bin')),'SHA256'],start['parent_pid'],10,last,end['utc']);seen.append('native_SHA256');last=t['utc']
     if t['returncode']==0 and not t['timeout']:
      assert t['stdout_raw']['path']==out+'/native_SHA256_stdout.bin'
      try:native=q.parse_native(io.local(t['stdout_raw']['path']).read_bytes())
      except ValueError:pass
      else:complete=True
   if complete:
    value=io.read(out+'/byte_result.json');result=q.finish(pre,native,asset,raw+'/'+asset['filename']);assert value['value']==result and last<=value['utc']<=end['utc']
    if result['ready']:assert io.local(result['byte_edition']).read_bytes()==b and io.sha(result['byte_edition'])==asset['expected_SHA256']
 complete=complete and end['seconds']<=start['deadline_seconds'];assert seen==end['children'] and end['required_stages_complete']==complete
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='VERIFIED_EXACT_WHEEL_BYTES' if complete and result['ready'] else 'NOT_READY',P2='ZIP_CONTENTS_CODE_LICENSE_RUNTIME_UNREVIEWED',P3='NO_PACKAGE_PARSE_INSTALL_MODEL_OR_NATIVE_ADMISSION',result=result,precheck=pre,actual_GETs_started=1 if seen else 0,native_hash_children_started=int('native_SHA256'in seen),all_owned_children_ended=True)
