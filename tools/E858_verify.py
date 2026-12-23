import zipfile,zlib,struct
from tools import E858_io as io,E858_reference as q
from tools.LR154_verify import process
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_sha256']==io.sha(source) and end['all_owned_children_ended'] and end['network_AST_code_review_extraction_install_model_native']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode,exe in [('producer',io.WORKER),('reference',io.BUNDLED)]:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,[exe,'-X','utf8','tools/E858_worker.py',mode,source,stem+'.json'],start['parent_pid'],30,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_sha256']==io.sha(source) and r['source_bytes']==io.local(source).stat().st_size and type(r['ready'])is bool and (r['value']is not None)==r['ready'] and r['no_code_AST_review_execution_extraction_install_model_or_native'];records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=120;assert end['complete']==complete
 ready=False;value=None;agreement=False
 if complete:
  if records[1]['ready']:assert records[1]['value']==q.inspect(io.local(source).read_bytes())
  else:
   try:q.inspect(io.local(source).read_bytes())
   except (ValueError,UnicodeError,zipfile.BadZipFile,zlib.error,struct.error,NotImplementedError):pass
   else:raise AssertionError('reference refusal not reproducible')
  agreement=records[0]['ready']==records[1]['ready'] and records[0]['value']==records[1]['value'];ready=agreement and records[0]['ready'];value=records[0]['value'] if ready else None
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='ARCHIVE_INTEGRITY_AND_EMBEDDED_IDENTITY' if ready else 'NOT_READY',P2='METADATA_LICENSE_ONLY_CODE_UNREVIEWED',P3='NO_EXTRACTION_INSTALL_MODEL_OR_NATIVE_ADMISSION',producer_reference_agree=agreement,projection=value,original_records=records,all_owned_children_ended=True)
