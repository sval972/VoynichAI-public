import json,collections
from tools.E865_reader import record
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','prediction_complete_52_current_identities_and_copies_agree']};p=a['projection']
 if p is not None:
  groups={}
  for row in p['files']:
   component=row['relative_path'].split('/')[0];g=groups.setdefault(component,dict(files=0,bytes=0));g['files']+=1;g['bytes']+=row['bytes']
  v['current_snapshot']=dict(file_count=p['file_count'],source_bytes=p['source_bytes'],canonical_current_index_SHA256=p['canonical_current_index_SHA256'],components=groups,raw_copies_exact=True,local_ignored_raw_not_clone_availability=True)
 v['worker_diagnostics']=[dict(mode=r['mode'],ready=r['value']['ready'],completed_files=len(r['value']['rows']),source_bytes=r['value']['source_bytes'],diagnostic=r['value']['diagnostic']) for r in a['original_records']]
 v['limits']='New current-byte baseline only for exact paths; not historical E877 hashes, directory/package completeness, declared ownership/version, signed publisher/RECORD integrity, semantic source review, code security or atomic future execution. Two independent path/hash implementations share OS/hash/storage primitives. Raw copies remain project-local/hash-bound/ignored, no fresh-clone promise. E874/E877 old indices/gates and all original failures/closed scopes/holdouts unchanged;14originalP0partials. No target imports/process exceptions/weights/model/source images/native or decipherment.';s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>14000:raise ValueError('E879 summary cap')
 return s
