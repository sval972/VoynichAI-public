import zipfile,zlib,struct
from tools import E860_io as io,E860_reference as q
from tools.LR154_verify import process

def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_sha256']==io.sha(source) and end['all_owned_children_ended'] and end['package_execution_install_network_weights_model_native']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode,exe in [('producer',io.WORKER),('reference',io.BUNDLED)]:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,[exe,'-X','utf8','tools/E860_worker.py',mode,source,stem+'.json'],start['parent_pid'],30,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_sha256']==io.sha(source) and r['source_bytes']==io.local(source).stat().st_size and type(r['ready'])is bool and (r['value']is not None)==r['ready'] and r['no_package_execution_install_network_weights_model_native'];records.append(r)
  for retained in r['retained_nonimported_assets']:assert io.local(retained['path']).is_relative_to(io.local(stem+'_assets')) and io.sha(retained['path'])==retained['SHA256']
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=120;assert end['complete']==complete
 value=None;agreement=False
 if complete:
  if io.synthetic(source):spec=io.read(source+'.spec.json');assets,expected,consumed=spec['assets'],spec['expected_config'],spec['consumed']
  else:assets=io.read(io.REG)['assets'];objects=[a['projection']['config_object'] for a in io.read('results/LR157/v1/independent_audit.json')['analyses'] if a['projection']['config_object']is not None];assert len(objects)==1;expected=objects[0]['model_cfg'];consumed=48894
  if records[1]['ready']:
   result,blobs,plain=q.inspect(io.local(source).read_bytes(),assets,expected,consumed);assert records[1]['value']==result
   for r in records:
    if r['ready']:
     assert len(r['retained_nonimported_assets'])==3
     for item,row in zip(r['retained_nonimported_assets'][:2],assets):assert io.local(item['path']).read_bytes()==blobs[row['name']]
     assert io.local(r['retained_nonimported_assets'][2]['path']).read_bytes()==plain
  else:
   try:q.inspect(io.local(source).read_bytes(),assets,expected,consumed)
   except (ValueError,UnicodeError,EOFError,zipfile.BadZipFile,zlib.error,struct.error,NotImplementedError):pass
   else:raise AssertionError('reference refusal not reproducible')
  agreement=records[0]['ready']==records[1]['ready'] and records[0]['value']==records[1]['value']
  if agreement and records[0]['ready']:value=records[0]['value']
 ready=value is not None
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='FIXED_ASSET_INTEGRITY' if ready else 'NOT_READY',P2='ARCHITECTURE_AND_TABLE_READY' if ready and value['architecture_exact_equal'] and value['vocabulary_structure_ready'] else 'NOT_READY',P3='NO_RUNTIME_WEIGHT_MODEL_OR_NATIVE_ADMISSION',producer_reference_agree=agreement,projection=value,original_records=records,all_owned_children_ended=True)
