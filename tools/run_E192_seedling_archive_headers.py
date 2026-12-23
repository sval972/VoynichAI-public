"""E192 pinned source acquisition and headers only; all translations quarantined."""
from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,urllib.error,hashlib,json,re,collections,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.corpus.quarantined_tar_headers import inspect_tar
O=Path('results/E192/v1');r=load('data/metadata/E192_preregistration.json');assert not (O/'acquisition.json').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];raw=Path('data/raw/E192_seedling_archive/udhr_unicode_pre2016.tar');assert not raw.exists();raw.parent.mkdir(parents=True,exist_ok=True);url=r['source_url'];started=datetime.now(timezone.utc).isoformat();status=None;body=b'';final=url;error=None;headers={}
try:
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI pinned source qualification'}),timeout=30) as response:status=response.status;final=response.url;headers={k.lower():v for k,v in response.headers.items() if k.lower() in ('date','content-type','etag','last-modified')};body=response.read(8000001)
except urllib.error.HTTPError as exc:status=exc.code;body=exc.read(8000000);error=str(exc)
except Exception as exc:error=type(exc).__name__+': '+str(exc)
raw.write_bytes(body);gitsha=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();acq=dict(url=url,final_url=final,status=status,started_utc=started,error=error,headers=headers,path=raw.as_posix(),bytes=len(body),sha256=sha(raw),Git_blob_SHA1=gitsha,expected_Git_blob_SHA1=r['expected_git_blob_SHA1'],quarantined_unparsed=True,payload_text_decoded=False);dump(O/'acquisition.json',acq)
if status!=200 or len(body)!=5457920 or gitsha!=r['expected_git_blob_SHA1']:dump(O/'qualification_failure.json',dict(stage='source_identity',acquisition_preserved=True));raise ValueError('Pinned source identity fails')
try:members=inspect_tar(body)
except Exception as exc:dump(O/'qualification_failure.json',dict(stage='headers',error=type(exc).__name__+': '+str(exc),raw_source_preserved=True));raise
regular=[];dirs=[];unknown=[]
for z in members:
 if z['type']=='directory':dirs.append(z);continue
 match=re.fullmatch(r'udhr-([A-Za-z0-9]+)(?:_(.*))?\.txt',z['name'].rsplit('/',1)[-1]);z={**z,'literal_base_id':match.group(1).lower() if match else None,'literal_variant_suffix':match.group(2) if match else None,'payload_role':'QUARANTINED_UNPARSED'};regular.append(z)
 if not match:unknown.append(z['name'])
counts=collections.Counter(z['name'] for z in members);duplicates=[dict(name=k,count=v) for k,v in sorted(counts.items()) if v>1];hashgroups=collections.defaultdict(list)
for z in regular:hashgroups[z['payload_sha256']].append(z['name'])
identical=[dict(sha256=k,names=v) for k,v in sorted(hashgroups.items()) if len(v)>1];ids=collections.defaultdict(list)
for z in regular:
 if z['literal_base_id'] is not None:ids[z['literal_base_id']].append(z['name'])
dump(O/'member_inventory.json',dict(all_header_members=members,regular_members=regular,directories=dirs,literal_base_id_groups=dict(sorted(ids.items())),unknown_name_formats=unknown,duplicate_paths=duplicates,identical_payload_groups=identical));pred=dict(regular_translation_files_388=len(regular)==388 and not unknown,literal_base_ids_352=len(ids)==352);dump(O/'summary.json',dict(source_identity_and_header_inspection_complete=True,archive_bytes=len(body),archive_sha256=sha(raw),Git_blob_SHA1=gitsha,members=len(members),regular_files=len(regular),directories=len(dirs),literal_base_ids=len(ids),unknown_filename_formats=len(unknown),duplicate_paths=len(duplicates),identical_payload_groups=len(identical),zero_byte_regular_files=sum(z['size']==0 for z in regular),documentary_predictions=pred,payloads_quarantined_unparsed=True,text_decoding_extraction_or_features=False,exact_original_Hauer380_cohort_identified=False,no_native_or_old_heldout_exposure=True));print(load(O/'summary.json'))
