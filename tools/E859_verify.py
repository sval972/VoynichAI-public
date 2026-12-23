import zipfile,zlib,struct
from tools import E859_io as io,E859_reference as q
from tools.LR154_verify import process

def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_sha256']==io.sha(source) and end['all_owned_children_ended'] and end['package_execution_install_network_weights_model_native']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode,exe in [('producer',io.WORKER),('reference',io.BUNDLED)]:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,[exe,'-X','utf8','tools/E859_worker.py',mode,source,stem+'.json'],start['parent_pid'],30,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_sha256']==io.sha(source) and r['source_bytes']==io.local(source).stat().st_size and type(r['ready'])is bool and (r['value']is not None)==r['ready'] and r['no_package_execution_install_network_weights_model_native'];records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=120;assert end['complete']==complete
 value=None;agreement=False;predictions={}
 if complete:
  if io.synthetic(source):spec=io.read(source+'.spec.json');rows,fixed=spec['rows'],spec['fixed'];expected=spec['expected_names']
  else:rows=io.read('results/E858/v1/independent_audit.json')['projection']['members'];reg=io.read(io.REG);fixed=reg['fixed_modules'];expected=reg['expected_names']
  if records[1]['ready']:assert records[1]['value']==q.inspect(io.local(source).read_bytes(),rows,fixed)
  else:
   try:q.inspect(io.local(source).read_bytes(),rows,fixed)
   except (ValueError,UnicodeError,SyntaxError,zipfile.BadZipFile,zlib.error,struct.error,NotImplementedError):pass
   else:raise AssertionError('reference refusal not reproducible')
  agreement=records[0]['ready']==records[1]['ready'] and records[0]['value']==records[1]['value']
  if agreement and records[0]['ready']:
   value=records[0]['value']
   for path,names in expected.items():
    module=next(v for v in value if v['path']==path);present={x.get('name') for x in module['outline']};predictions[path]={n:n in present for n in names}
 ready=value is not None and all(all(v.values()) for v in predictions.values())
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='FIXED_SIX_MODULE_BYTES_SYNTAX_AND_LOCATORS' if ready else 'NOT_READY',P2='CODE_REVIEW_PENDING_EXCLUSIVE_VIEWS',P3='NO_PACKAGE_EXECUTION_INSTALL_NETWORK_WEIGHTS_MODEL_OR_NATIVE',producer_reference_agree=agreement,projection=value,predictions=predictions,original_records=records,all_owned_children_ended=True)
