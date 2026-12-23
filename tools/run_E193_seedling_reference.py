from pathlib import Path
import sys,gzip,json,hashlib,unicodedata,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.corpus.seedling_reference import byte_roles,reference_views
O=Path('results/E193/v1');r=load('data/metadata/E193_preregistration.json');assert not (O/'reference_records.jsonl.gz').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];body=Path('data/raw/E192_seedling_archive/udhr_unicode_pre2016.tar').read_bytes();inv=load('results/E192/v2/member_inventory.json');records=[]
for i,z in enumerate(inv['regular_members']):
 p=body[z['payload_offset']:z['payload_offset']+z['size']];assert hashlib.sha256(p).hexdigest()==z['payload_sha256'];roles=byte_roles(p);rec=dict(member_index=i,name=z['name'],literal_base_id=z['literal_base_id'],literal_variant_suffix=z['literal_variant_suffix'],payload_sha256=z['payload_sha256'],role_allocation=roles,decoded_roles=['DOCUMENTARY_HEADER_REFERENCE','REFERENCE_TRAIN'],closed_roles=['CAL_CLOSED','FINAL_CLOSED']);decoded={}
 for q in roles['roles'][:2]:
  v=p[q['start_byte']:q['end_byte']]
  try:
   t=v.decode('utf8',errors='strict');assert t.encode('utf8')==v;decoded[q['role']]=dict(status='strict_UTF8_pass',text=t)
  except UnicodeDecodeError as e:decoded[q['role']]=dict(status='strict_UTF8_fail',error_start=e.start,error_end=e.end,reason=e.reason)
 rec['reference_decoding']=decoded
 if decoded['REFERENCE_TRAIN']['status']=='strict_UTF8_pass':
  t=decoded['REFERENCE_TRAIN']['text'];views,audit=reference_views(t);rec['reference_views']=views;rec['normalization_audit']=audit;rec['view_counts']={k:dict(tokens=len(v),codepoints=sum(len(w) for w in v),longer_than50=sum(len(w)>50 for w in v),distinct_tokens=len(set(v))) for k,v in views.items()}
 else:rec['reference_views']=None;rec['normalization_audit']=None;rec['view_counts']=None
 records.append(rec)
(O/'reference_records.jsonl.gz').write_bytes(gzip.compress(''.join(json.dumps(z,ensure_ascii=False,separators=(',',':'))+'\n' for z in records).encode('utf8'),mtime=0));dump(O/'role_manifest.json',dict(source_archive_sha256=sha('data/raw/E192_seedling_archive/udhr_unicode_pre2016.tar'),member_roles=[{k:z[k] for k in ('member_index','name','literal_base_id','literal_variant_suffix','payload_sha256','role_allocation','decoded_roles','closed_roles')} for z in records],all_member_rows_retained=True,closed_text_decoded=False));counts={k:dict(documents=sum(z['reference_views'] is not None and bool(z['reference_views'][k]) for z in records),tokens=sum(z['view_counts'][k]['tokens'] for z in records if z['view_counts']),codepoints=sum(z['view_counts'][k]['codepoints'] for z in records if z['view_counts']),longer_than50=sum(z['view_counts'][k]['longer_than50'] for z in records if z['view_counts'])) for k in ('LITERAL_WS','LETTER_RUN_NFC_LOWER')};passing=sum(all(q['status']=='strict_UTF8_pass' for q in z['reference_decoding'].values()) for z in records);nonempty=sum(z['reference_views'] is not None and bool(z['reference_views']['LITERAL_WS']) and bool(z['reference_views']['LETTER_RUN_NFC_LOWER']) for z in records);dump(O/'summary.json',dict(member_rows=len(records),literal_base_ids=len(set(z['literal_base_id'] for z in records)),strict_allowed_range_decoding_pass_rows=passing,nonempty_both_reference_view_rows=nonempty,view_counts=counts,readiness_diagnostics=dict(all_allowed_ranges_strict_UTF8=passing==len(records),all_reference_views_nonempty=nonempty==len(records)),python=platform.python_version(),unicode_version=unicodedata.unidata_version,closed_text_or_features_exposed=False,original380_cohort_certified=False,header_semantics_certified=False,reference_only_adaptive_source_qualification=True));print(load(O/'summary.json'))
