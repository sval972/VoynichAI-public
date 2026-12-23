"""E192 pinned source acquisition and headers only; all translations quarantined."""
from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,urllib.error,hashlib,json,re,collections,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.corpus.quarantined_tar_headers_v2 import inspect_tar
O=Path('results/E192/v2');r=load('data/metadata/E192_header_amendment_v2.json');assert not (O/'member_inventory.json').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];raw=Path('data/raw/E192_seedling_archive/udhr_unicode_pre2016.tar');body=raw.read_bytes();original=load('data/metadata/E192_preregistration.json');acq=load('results/E192/v1/acquisition.json');gitsha=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
assert acq['status']==200 and len(body)==5457920 and gitsha==original['expected_git_blob_SHA1']==acq['Git_blob_SHA1'] and sha(raw)==acq['sha256']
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
