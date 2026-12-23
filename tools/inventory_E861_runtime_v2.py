from pathlib import Path
import sys,json,csv,io as bytesio,re,email.parser,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now,scalar
from tools.E861_inventory_contract_v2 import contained,file_identity,declared
reg=read('data/metadata/E861_preregistration.json')
amend=read('data/metadata/E861_preimport_inventory_amendment_v2.json')
for p,h in amend['bindings'].items():assert sha(p)==h,p
qual=read('results/E861/v1/inventory_qualification_v2/qualification.json');assert qual['status']=='PASS' and qual['source_free']
g=read('logs/storage_resume_2026_10_03/E861_inventory_qualification_v2_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p,h in reg['bindings'].items():assert sha(p)==h,p
for p in ['data/metadata/E861_code_freeze.json','results/E861/v1/run']:assert not (R/p).exists()
out='results/E861/v1/payload_inventory_v2';(R/out).mkdir(parents=True);(R/out/'raw').mkdir();profiles=[];allfiles={};excluded=[];total=0;canon=lambda s:re.sub('[-_.]+','-',s).lower()
sites=[(R/reg['ordered_direct_sites'][0]).resolve(),Path(reg['ordered_direct_sites'][1]).resolve(),(R/reg['ordered_direct_sites'][2]).resolve()]
for number,(name,siteindex) in enumerate([('torch',0),('torchvision',2),('numpy',1),('Pillow',1)]):
 site=sites[siteindex];matches=[]
 for entry in site.glob('*.dist-info'):
  if not canon(entry.name).startswith(canon(name)+'-'):continue
  metadata=entry/'METADATA';b=metadata.read_bytes()
  if len(b)>1048576:raise ValueError('METADATA cap')
  m=email.parser.Parser().parsestr(scalar(b.decode('utf8')),headersonly=True)
  if canon(m.get('Name',''))==canon(name):matches.append((entry,b,m))
 assert len(matches)==1,name
 entry,rawmetadata,m=matches[0];assert m['Version']==reg['expected_versions'][name],name
 record=(entry/'RECORD').read_bytes();prefix=out+'/raw/'+str(number)+'_'+canon(name)
 (R/(prefix+'_METADATA.txt')).open('xb').write(rawmetadata);(R/(prefix+'_RECORD.csv')).open('xb').write(record)
 rows=list(csv.reader(bytesio.StringIO(scalar(record.decode('utf8')),newline='')));assert len(rows)<=40000;seen=set();files=[]
 for row in rows:
  if len(row)!=3 or row[0]in seen:raise ValueError('RECORD fields/duplicate')
  filename,encoded,size=row;seen.add(filename);p=contained(site,filename)
  if p.suffix=='.pyc' or '__pycache__'in p.parts:excluded.append(dict(distribution=name,record_name=filename,reason='REGISTERED_GENERATED_BYTECODE_EXCLUSION'));continue
  if not p.is_file():raise ValueError('missing RECORD payload: '+str(p))
  n,digest=file_identity(p);isrecord=p==entry/'RECORD';declared_status=declared(encoded,size,n,digest,is_record=isrecord)
  identity=dict(path=p.as_posix(),bytes=n,SHA256=digest,RECORD_name=filename,declared_hash=encoded,declared_size=size,declared_integrity_status=declared_status,record_row_index=len(seen)-1)
  files.append(identity)
  if p.as_posix()not in allfiles:
   allfiles[p.as_posix()]=identity;total+=n
   if len(allfiles)>reg['max_inventory_files'] or total>reg['max_inventory_bytes']:raise ValueError('total payload inventory cap')
 profiles.append(dict(name=name,version=m['Version'],direct_site=site.as_posix(),dist_info=entry.as_posix(),METADATA_copy=prefix+'_METADATA.txt',METADATA_SHA256=sha(prefix+'_METADATA.txt'),RECORD_copy=prefix+'_RECORD.csv',RECORD_SHA256=sha(prefix+'_RECORD.csv'),declared_Requires_Dist=m.get_all('Requires-Dist')or[],payloads=files))
 aliases={}
 for item in files:aliases.setdefault(item['path'],[]).append(item['RECORD_name'])
 profiles[-1]['literal_record_path_aliases']={p:names for p,names in aliases.items() if len(names)>1}
 profiles[-1]['missing_declared_hash_rows']=sum(x['declared_integrity_status']=='UNKNOWN_CURRENT_BYTES_ONLY_DECLARED_CHECKSUM_MISSING' for x in files)
 write(out+'/distribution_'+str(number)+'.json',profiles[-1])
 print(json.dumps(dict(distribution=name,version=m['Version'],files=len(files),cumulative_files=len(allfiles),cumulative_bytes=total)),flush=True)
write(out+'/inventory.json',dict(utc=now(),parent_pid=os.getpid(),profiles=profiles,unique_payload_files=len(allfiles),total_payload_bytes=total,excluded_generated_bytecode=excluded,all_current_nonbytecode_payloads_fingerprinted=True,declared_checksums_verified_when_present=True,missing_declared_checksums_preserved_UNKNOWN=True,installed_bytes_not_original_wheel_or_authorship_proof=True,no_target_package_import_or_execution=True,no_environment_changes_install_network_model_or_native=True))
write(out+'/artifact_manifest.json',dict(utc=now(),bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/out).rglob('*') if p.is_file()},selected_payload_identity_is_inside_inventory=True))
print(json.dumps(dict(status='COMPLETE_INSTALLED_PAYLOAD_INVENTORY',files=len(allfiles),bytes=total,excluded_bytecode=len(excluded))))
