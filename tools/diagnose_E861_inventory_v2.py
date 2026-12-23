from pathlib import Path
import sys,csv,io as bytesio,json,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
from tools.E861_inventory_contract_v2 import contained,file_identity,declared
g=read('logs/storage_resume_2026_10_03/OP_E861_payload_inventory_v2_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason'];reg=read('data/metadata/E861_preregistration.json');site=Path(reg['ordered_direct_sites'][1]);out='results/E861/v1/inventory_v2_diagnostic';(R/out).mkdir();results=[]
for name in ['numpy','pillow']:
 entries=[p for p in site.glob('*.dist-info') if p.name.lower().startswith(name+'-')];assert len(entries)==1;entry=entries[0];raw=(entry/'RECORD').read_bytes();dest=out+'/'+name+'_RECORD.csv';(R/dest).open('xb').write(raw);rows=list(csv.reader(bytesio.StringIO(raw.decode('utf8'),newline='')));assert len(rows)<40000;issues=[];passed=0;unknown=0;skipped=0
 for filename,encoded,size in rows:
  p=contained(site,filename)
  if p.suffix=='.pyc' or '__pycache__'in p.parts:skipped+=1;continue
  if not p.is_file():issues.append(dict(raw_name=filename,kind='MISSING_PAYLOAD',declared_hash=encoded,declared_size=size));continue
  n,h=file_identity(p)
  try:status=declared(encoded,size,n,h,p==entry/'RECORD')
  except ValueError as e:issues.append(dict(raw_name=filename,resolved_path=p.as_posix(),kind=str(e),declared_hash=encoded,declared_size=size,current_bytes=n,current_SHA256=h))
  else:
   if status=='PRESENT_DECLARED_SHA256_MATCH':passed+=1
   else:unknown+=1
 results.append(dict(distribution=name,record_copy=dest,record_SHA256=sha(dest),declared_matches=passed,unknown_declared_hash=unknown,skipped_bytecode=skipped,mismatches_or_missing=issues))
write(out+'/diagnostic.json',dict(utc=now(),metadata_file_identity_only_no_semantic_payload_review=True,no_target_imports_or_environment_mutation=True,profiles=results));print(json.dumps(results,indent=2))
