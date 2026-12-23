from pathlib import Path
import sys,json,csv,io as bytesio,re,email.parser
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now,scalar
from tools.E861_inventory_contract_v2 import contained,file_identity,declared
from tools.E861_inventory_exceptions import known_current_mismatch
reg=read('data/metadata/E861_preregistration.json');amend=read('data/metadata/E861_preimport_inventory_amendment_v3.json')
for p,h in {**reg['bindings'],**amend['bindings']}.items():assert sha(p)==h,p
for p in ['data/metadata/E861_code_freeze.json','results/E861/v1/run']:assert not (R/p).exists()
q=read('results/E861/v1/inventory_qualification_v3/qualification.json');assert q['status']=='PASS' and q['source_free'];g=read('logs/storage_resume_2026_10_03/E861_inventory_qualification_v3_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
out='results/E861/v1/payload_inventory_v3';(R/out).mkdir();(R/out/'raw').mkdir();profiles=[];allfiles={};excluded=[];total=0;allowed=amend['known_exact_current_byte_exceptions'];seen_exceptions=set()
for index in [0,1]:
 path='results/E861/v1/payload_inventory_v2/distribution_'+str(index)+'.json';profile=read(path);assert sha(path)==amend['bindings'][path]
 for label in ['METADATA','RECORD']:
  assert sha(profile[label+'_copy'])==profile[label+'_SHA256'];assert file_identity(Path(profile['dist_info'])/label)[1]==profile[label+'_SHA256']
 for row in profile['payloads']:
  p=Path(row['path']);assert p.is_file() and p.stat().st_size==row['bytes']
  if row['path']not in allfiles:allfiles[row['path']]=row;total+=row['bytes']
 for filename,encoded,size in csv.reader(bytesio.StringIO((R/profile['RECORD_copy']).read_text(encoding='utf8'),newline='')):
  p=contained(profile['direct_site'],filename)
  if p.suffix=='.pyc' or '__pycache__'in p.parts:excluded.append(dict(distribution=profile['name'],record_name=filename,reason='REGISTERED_GENERATED_BYTECODE_EXCLUSION'))
 profile['snapshot_basis']=dict(reused_completed_profile=path,SHA256=sha(path),original_guard='logs/storage_resume_2026_10_03/OP_E861_payload_inventory_v2_guard.json',fresh_metadata_RECORD_and_file_size_checks_only=True,no_fresh_global_payload_hash_replay=True);profiles.append(profile)
site=Path(reg['ordered_direct_sites'][1]);canon=lambda s:re.sub('[-_.]+','-',s).lower()
for number,name in [(2,'numpy'),(3,'Pillow')]:
 entries=[p for p in site.glob('*.dist-info') if canon(p.name).startswith(canon(name)+'-')];assert len(entries)==1;entry=entries[0];metadata=(entry/'METADATA').read_bytes();assert len(metadata)<=1048576;headers=email.parser.Parser().parsestr(scalar(metadata.decode('utf8')),headersonly=True);assert headers['Version']==reg['expected_versions'][name] and canon(headers['Name'])==canon(name);raw=(entry/'RECORD').read_bytes();prefix=out+'/raw/'+str(number)+'_'+canon(name);(R/(prefix+'_METADATA.txt')).open('xb').write(metadata);(R/(prefix+'_RECORD.csv')).open('xb').write(raw);rows=list(csv.reader(bytesio.StringIO(scalar(raw.decode('utf8')),newline='')));assert len(rows)<=40000;seen=set();files=[]
 for rowindex,row in enumerate(rows):
  if len(row)!=3 or row[0]in seen:raise ValueError('RECORD fields/duplicate')
  filename,encoded,size=row;seen.add(filename);p=contained(site,filename)
  if p.suffix=='.pyc' or '__pycache__'in p.parts:excluded.append(dict(distribution=name,record_name=filename,reason='REGISTERED_GENERATED_BYTECODE_EXCLUSION'));continue
  if not p.is_file():raise ValueError('missing payload')
  n,h=file_identity(p)
  try:status=declared(encoded,size,n,h,p==entry/'RECORD')
  except ValueError:status=known_current_mismatch(filename,p.as_posix(),encoded,size,n,h,allowed);seen_exceptions.add((filename,p.as_posix()))
  identity=dict(path=p.as_posix(),bytes=n,SHA256=h,RECORD_name=filename,declared_hash=encoded,declared_size=size,declared_integrity_status=status,record_row_index=rowindex);files.append(identity)
  if p.as_posix()not in allfiles:allfiles[p.as_posix()]=identity;total+=n
  if len(allfiles)>reg['max_inventory_files'] or total>reg['max_inventory_bytes']:raise ValueError('inventory cap')
 profile=dict(name=name,version=headers['Version'],direct_site=site.as_posix(),dist_info=entry.as_posix(),METADATA_copy=prefix+'_METADATA.txt',METADATA_SHA256=sha(prefix+'_METADATA.txt'),RECORD_copy=prefix+'_RECORD.csv',RECORD_SHA256=sha(prefix+'_RECORD.csv'),declared_Requires_Dist=headers.get_all('Requires-Dist')or[],payloads=files,snapshot_basis=dict(fresh_current_payload_hashes=True,utc=now()),known_RECORD_mismatch_rows=sum(x['declared_integrity_status']=='KNOWN_RECORD_MISMATCH_CURRENT_BYTES_ONLY' for x in files));profiles.append(profile);write(out+'/distribution_'+str(number)+'.json',profile);print(json.dumps(dict(distribution=name,files=len(files),known_RECORD_mismatches=profile['known_RECORD_mismatch_rows'])),flush=True)
assert len(seen_exceptions)==30
write(out+'/inventory.json',dict(utc=now(),profiles=profiles,unique_payload_files=len(allfiles),total_payload_bytes=total,excluded_generated_bytecode=excluded,known_current_RECORD_mismatches=30,all_declared_mismatches_preserved_not_repaired=True,source_provenance_cause_UNKNOWN=True,reused_completed_Torch_torchvision_profiles_not_fresh_global_replay=True,no_target_import_environment_change_or_model=True))
paths=[p.relative_to(R).as_posix() for p in (R/out).rglob('*') if p.is_file()]+[p[label+'_copy'] for p in profiles for label in ['METADATA','RECORD']]+['results/E861/v1/payload_inventory_v2/distribution_'+str(i)+'.json' for i in [0,1]]
write(out+'/artifact_manifest.json',dict(utc=now(),bindings={p:sha(p) for p in sorted(set(paths))},current_byte_snapshots_not_original_wheel_or_security_proof=True));print(json.dumps(dict(status='COMPLETE_MIXED_SNAPSHOT_CURRENT_BYTE_INVENTORY',files=len(allfiles),bytes=total,known_exceptions=30,excluded_bytecode=len(excluded))))
