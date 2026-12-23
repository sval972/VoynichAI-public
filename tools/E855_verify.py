from tools import E855_io as io,E855_reference as q
from tools.LR154_verify import process
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and end['all_owned_children_ended'] and end['network_pixel_decode_views_install_weights_model_native']==0
 last=start['utc'];seen=[];records=[];complete=True
 for mode,exe in [('producer',io.WORKER),('reference',io.BUNDLED)]:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,[exe,'-X','utf8','tools/E855_worker.py',mode,source,stem+'.json'],start['parent_pid'],30,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source']==source and r['source_sha256']==io.sha(source if source!='ACTUAL_REGISTERED_INPUTS' else io.REG) and r['no_pixel_decode_or_model_execution'];records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=120;assert end['complete']==complete
 ready=False;value=None;digest=None
 if complete:
  assert records[0]['ready']==records[1]['ready']
  b=io.read(source) if source!='ACTUAL_REGISTERED_INPUTS' else io.bundle()
  if records[0]['ready']:
   value=records[0]['value'];assert value==records[1]['value']==q.compile(b);digest=q.canonical_hash(value);assert records[0]['canonical_design_sha256']==records[1]['canonical_design_sha256']==digest;ready=True
  else:
   try:q.compile(b)
   except (ValueError,KeyError,TypeError,IndexError):pass
   else:raise AssertionError('unsupported-input refusal disagreement')
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='COMPLETE_FOUR_SOURCE_IDENTITIES' if ready else 'NOT_READY',P2='FROZEN_PROSPECTIVE_CONTROL_DESIGN_ONLY',P3='NO_RUNTIME_WEIGHT_MODEL_OR_NATIVE_ADMISSION',design=value,canonical_design_sha256=digest,original_records=records,all_owned_children_ended=True)
