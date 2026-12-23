import zipfile,zlib,struct
from tools import E867_io as io,E867_reference as q
from tools.run_E867 import command
from tools.LR154_verify import process

def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['network_code_review_extraction_install_model_native']==0;last=start['utc'];seen=[];workers=[];complete=True;profiles=io.read(source)['profiles'];assert len(profiles)==6
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,command(mode,source,stem+'.json'),start['parent_pid'],30,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['profiles_SHA256']==io.sha(source) and r['no_target_tooling_imports_code_review_extraction_install_model_native'] and len(r['records'])==6
  for i,x in enumerate(r['records']):assert x['index']==i and x['source_path']==profiles[i]['source_path'] and x['source_SHA256']==profiles[i]['expected_SHA256']==io.sha(x['source_path']) and x['source_bytes']==profiles[i]['expected_size']==io.local(x['source_path']).stat().st_size and type(x['ready'])is bool and (x['value']is not None)==x['ready']
  workers.append(r)
 assert seen==end['children'];complete=complete and len(workers)==2 and end['seconds']<=120;assert complete==end['complete'];agree=False;projection=[]
 if complete:
  for p,x in zip(profiles,workers[1]['records']):
   raw=io.local(p['source_path']).read_bytes()
   if x['ready']:assert x['value']==q.inspect(raw,p)
   else:
    try:q.inspect(raw,p)
    except (ValueError,UnicodeError,zipfile.BadZipFile,zlib.error,struct.error,NotImplementedError):pass
    else:raise AssertionError('reference refusal not reproduced')
  agree=all(x['ready']==y['ready'] and x['value']==y['value'] for x,y in zip(workers[0]['records'],workers[1]['records']))
  if agree:projection=[x['value'] for x in workers[0]['records']]
 integrities=complete and agree and all(v is not None for v in projection);identities=integrities and all(v['metadata']['identity_all'] for v in projection);deps=integrities and all(v['metadata']['comparisons']['requires_dist_literal_equal']is not False for v in projection)
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='SIX_ARCHIVE_RECORD_INTEGRITIES' if integrities else 'NOT_READY',P2='SIX_EMBEDDED_IDENTITIES_ONLY' if identities else 'NOT_READY',P3='NO_INSTALL_TARGET_IMPORT_WEIGHTS_MODEL_NATIVE',producer_reference_agree=agree,projection=projection,original_worker_records=workers,prediction_all_integrities=integrities,prediction_all_identities=identities,prediction_nonnull_requires_dist_literal_match=deps,all_owned_children_ended=True)
