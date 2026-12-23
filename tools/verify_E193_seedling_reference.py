from pathlib import Path
import sys,gzip,json,hashlib,unicodedata,platform,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E193/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E193_preregistration.json')
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];q=subprocess.run([sys.executable,'-m','unittest','tests.test_seedling_reference'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 14 tests' in q.stderr;records=[json.loads(t) for t in gzip.decompress((O/'reference_records.jsonl.gz').read_bytes()).decode('utf8').splitlines()];inv=load('results/E192/v2/member_inventory.json')['regular_members'];body=Path('data/raw/E192_seedling_archive/udhr_unicode_pre2016.tar').read_bytes();expected=[];rolechecks=tokenchecks=0
for i,z in enumerate(inv):
 p=body[z['payload_offset']:z['payload_offset']+z['size']];assert hashlib.sha256(p).hexdigest()==z['payload_sha256'];boundaries=[0];pos=0
 while pos<len(p):
  lf=p.find(b'\n',pos);pos=lf+1 if lf>=0 else len(p);boundaries.append(pos)
 L=len(boundaries)-1;H=min(4,L);N=L-H;T=(N*66)//100;C=(N*17)//100;cuts=[0,H,H+T,H+T+C,L];roles=[]
 for role,a,b in zip(('DOCUMENTARY_HEADER_REFERENCE','REFERENCE_TRAIN','CAL_CLOSED','FINAL_CLOSED'),cuts,cuts[1:]):
  left=boundaries[a];right=boundaries[b];roles.append(dict(role=role,first_line=a,line_count=b-a,start_byte=left,end_byte=right,byte_count=right-left,sha256=hashlib.sha256(p[left:right]).hexdigest()));rolechecks+=1
 allocation=dict(total_LF_lines=L,body_lines=N,roles=roles);rec=dict(member_index=i,name=z['name'],literal_base_id=z['literal_base_id'],literal_variant_suffix=z['literal_variant_suffix'],payload_sha256=z['payload_sha256'],role_allocation=allocation,decoded_roles=['DOCUMENTARY_HEADER_REFERENCE','REFERENCE_TRAIN'],closed_roles=['CAL_CLOSED','FINAL_CLOSED']);decoded={}
 for a in roles[:2]:
  b=p[a['start_byte']:a['end_byte']]
  try:t=b.decode('utf8');assert t.encode('utf8')==b;decoded[a['role']]=dict(status='strict_UTF8_pass',text=t)
  except UnicodeDecodeError as e:decoded[a['role']]=dict(status='strict_UTF8_fail',error_start=e.start,error_end=e.end,reason=e.reason)
 rec['reference_decoding']=decoded
 if decoded['REFERENCE_TRAIN']['status']=='strict_UTF8_pass':
  text=decoded['REFERENCE_TRAIN']['text'];nfc=unicodedata.normalize('NFC',text);nt=nfc.lower();literal=[];letters=[];pos=0
  while pos<len(text):
   if text[pos].isspace():pos+=1;continue
   start=pos
   while pos<len(text) and not text[pos].isspace():pos+=1
   literal.append(text[start:pos])
  pos=0;orphan=0
  while pos<len(nt):
   c=unicodedata.category(nt[pos])[0]
   if c!='L':orphan+=int(c=='M');pos+=1;continue
   start=pos;pos+=1
   while pos<len(nt) and unicodedata.category(nt[pos])[0] in ('L','M'):pos+=1
   letters.append(nt[start:pos])
  views=dict(LITERAL_WS=literal,LETTER_RUN_NFC_LOWER=letters);rec['reference_views']=views;rec['normalization_audit']=dict(NFC_changes=nfc!=text,lowercase_changes=nt!=nfc,orphan_mark_count=orphan,reference_codepoints=len(text),normalized_codepoints=len(nt));rec['view_counts']={k:dict(tokens=len(v),codepoints=sum(map(len,v)),longer_than50=sum(len(w)>50 for w in v),distinct_tokens=len(set(v))) for k,v in views.items()};tokenchecks+=sum(map(len,views.values()))
 else:rec['reference_views']=None;rec['normalization_audit']=None;rec['view_counts']=None
 assert records[i]==rec,z['name'];expected.append(rec)
assert len(records)==len(expected)==388;manifest=load(O/'role_manifest.json');assert manifest==dict(source_archive_sha256=sha('data/raw/E192_seedling_archive/udhr_unicode_pre2016.tar'),member_roles=[{k:z[k] for k in ('member_index','name','literal_base_id','literal_variant_suffix','payload_sha256','role_allocation','decoded_roles','closed_roles')} for z in expected],all_member_rows_retained=True,closed_text_decoded=False);counts={k:dict(documents=sum(z['reference_views'] is not None and bool(z['reference_views'][k]) for z in expected),tokens=sum(z['view_counts'][k]['tokens'] for z in expected if z['view_counts']),codepoints=sum(z['view_counts'][k]['codepoints'] for z in expected if z['view_counts']),longer_than50=sum(z['view_counts'][k]['longer_than50'] for z in expected if z['view_counts'])) for k in ('LITERAL_WS','LETTER_RUN_NFC_LOWER')};passing=sum(all(q['status']=='strict_UTF8_pass' for q in z['reference_decoding'].values()) for z in expected);nonempty=sum(z['reference_views'] is not None and bool(z['reference_views']['LITERAL_WS']) and bool(z['reference_views']['LETTER_RUN_NFC_LOWER']) for z in expected);summary=dict(member_rows=len(expected),literal_base_ids=len(set(z['literal_base_id'] for z in expected)),strict_allowed_range_decoding_pass_rows=passing,nonempty_both_reference_view_rows=nonempty,view_counts=counts,readiness_diagnostics=dict(all_allowed_ranges_strict_UTF8=passing==len(expected),all_reference_views_nonempty=nonempty==len(expected)),python=platform.python_version(),unicode_version=unicodedata.unidata_version,closed_text_or_features_exposed=False,original380_cohort_certified=False,header_semantics_certified=False,reference_only_adaptive_source_qualification=True);assert load(O/'summary.json')==summary;prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=14,independent_member_rows=388,independent_role_ranges=rolechecks,reference_tokens_verified=tokenchecks,strict_reference_byte_roundtrips=True,closed_text_decoded=False,prior_unique_hash_checks=len(prior)));print(load(O/'validation.json'))
