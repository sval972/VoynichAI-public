from tools import E869_io as io,E869_reference as q
from tools.E869_inputs import inputs,confined
from tools.run_E869 import command
from tools.LR154_verify import process

def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['target_execution_requests_resolver_existing_environment_mutation']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode,cap in [('writer',60),('reference',30)]:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,command(mode,source,out),start['parent_pid'],cap,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['source_SHA256']==io.sha(source) and type(r['ready'])is bool
  if mode=='writer':assert r['writer_pid']==s['child_pid'] and l['utc']<=r['started_utc']<=r['utc']
  records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=180;assert complete==end['complete'];value=None;agree=False;verified=None
 if complete:
  data=inputs(source,io.BASE,io.REG);root,site=confined(data,io.BASE,io.synthetic(out));assert start['overlay_root']==data['overlay_root'] and start['overlay_site']==data['overlay_site'] and start['root_absent_at_start'];w,r=records;assert w['no_target_execution_request_resolver_or_existing_site_mutation'] and r['no_target_execution_or_requests'] and r['writer_SHA256']==io.sha(out+'/writer.json')
  try:value=q.plan(data);ready=True
  except (ValueError,UnicodeError):ready=False
  assert w['ready']==r['ready']==ready
  if ready:
   assert w['plan']==r['plan']==value and w['written_files']==value['files'];verified=q.verify_filesystem(data,value);assert verified==r['verified_filesystem'];pre=io.read(out+'/prewrite.json');assert pre['ready'] and pre['plan']==value and pre['root_absent_before_writes'] and pre['writer_pid']==w['writer_pid'] and w['started_utc']<=pre['utc']<=w['utc'];agree=True
  else:assert not root.exists() and w['written_files']==[] and r['source_refusal_reproduced'];agree=True
 good=complete and agree and value is not None and verified is not None and verified['all_exact']
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='SEVEN_WHEEL_FILES_MATERIALIZED_VERIFIED' if good else 'NOT_READY',P2='FILE_OVERLAY_ONLY_NOT_RUNTIME_MODEL_READY',P3='NO_TARGET_PACKAGE_EXECUTION_WEIGHTS_MODEL_NATIVE',producer_reference_agree=agree,projection=value,verified_filesystem=verified,original_records=records,prediction_exact_overlay=good,all_owned_children_ended=True)
