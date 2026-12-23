from pathlib import Path
from datetime import datetime,timezone
import sys,os,time,json,gzip,hashlib,subprocess,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.corpus.seedling_reference import reference_views
from src.statistics.seedling_known_source import VIEWS,METHODS,feature_counts,score_matrices,decide,summarize
from src.imaging.native_checkpoint_io import native_verified_npz
O=Path('results/E194/v1');r=load('data/metadata/E194_preregistration.json');assert not (O/'corpus_records.jsonl.gz').exists();start=time.perf_counter()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];old=[json.loads(x) for x in gzip.decompress(Path('results/E193/v1/reference_records.jsonl.gz').read_bytes()).decode('utf8').splitlines()];inv=load('results/E192/v2/member_inventory.json')['regular_members'];body=Path('data/raw/E192_seedling_archive/udhr_unicode_pre2016.tar').read_bytes();rows=[];runtime=Path('data/interim/E194_runtime');assert not runtime.exists();runtime.mkdir(parents=True);tmp=runtime/'tmp';tmp.mkdir();request=dict(cases=[],pairs=[]);ledger=[]
for i,(z,m) in enumerate(zip(old,inv)):
 ref=z['reference_decoding']['DOCUMENTARY_HEADER_REFERENCE']['text']+z['reference_decoding']['REFERENCE_TRAIN']['text'];views,ra=reference_views(ref);a=z['role_allocation']['roles'][2];payload=body[m['payload_offset']:m['payload_offset']+m['size']];q=payload[a['start_byte']:a['end_byte']];assert hashlib.sha256(q).hexdigest()==a['sha256']
 try:query=q.decode('utf8');assert query.encode('utf8')==q;qviews,qa=reference_views(query);status='strict_UTF8_pass';error=None
 except UnicodeDecodeError as e:query=None;qviews={v:[] for v in VIEWS};qa=None;status='strict_UTF8_fail';error=dict(start=e.start,end=e.end,reason=e.reason)
 rec=dict(member_index=i,name=z['name'],truth=z['literal_base_id'],literal_variant_suffix=z['literal_variant_suffix'],reference_text=ref,reference_views=views,reference_audit=ra,CAL_status=status,CAL_error=error,CAL_text=query,CAL_views=qviews,CAL_audit=qa,CAL_role_sha256=a['sha256'],FINAL_decoded=False);rows.append(rec)
 for role,vw in [('REFERENCE',views),('CAL',qviews)]:
  for view,words in vw.items():
   cid=f'{role}__{view}__{i:03d}';p=runtime/(cid+'.txt');raw=(' '.join(words)+'\n').encode('utf8');p.write_bytes(raw);request['cases'].append(dict(id=cid,path=p.as_posix()));ledger.append(dict(id=cid,path=p.as_posix(),sha256=sha(p),tokens=len(words),longer_than50=sum(len(w)>50 for w in words),source_member=z['name'],role=role,view=view))
(O/'corpus_records.jsonl.gz').write_bytes(gzip.compress(''.join(json.dumps(z,ensure_ascii=False,separators=(',',':'))+'\n' for z in rows).encode('utf8'),mtime=0));dump(O/'input_ledger.json',ledger);dump(runtime/'request.json',request);env=os.environ.copy();env.update(PERL_HASH_SEED='0',PERL_PERTURB_KEYS='0',TMPDIR=str(tmp.resolve()),TEMP=str(tmp.resolve()),TMP=str(tmp.resolve()));args=[r['perl'],'-I',str(Path('data/interim/E060_runtime').resolve()),str(Path('tools/hk_control_probe.pl').resolve()),str((runtime/'request.json').resolve())];tick=time.perf_counter();p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=180);(O/'module.stdout').write_bytes(p.stdout);(O/'module.stderr').write_bytes(p.stderr);dump(O/'process.json',dict(args=args,returncode=p.returncode,seconds=time.perf_counter()-tick));assert p.returncode==0,p.stderr;module=json.loads(p.stdout.decode('utf8'));assert module['distances']=={} or module['distances']==[];features=module['features'];dump(O/'module_features.json',features);allfeatures={}
for c in request['cases']:
 words=next(x for x in ledger if x['id']==c['id']);i=int(c['id'].rsplit('__',1)[1]);role,view,_=c['id'].split('__');computed=feature_counts(rows[i]['reference_views' if role=='REFERENCE' else 'CAL_views'][view]);original=features[c['id']];assert set(original['pattern'])==set(computed['pattern']) and len(original['frequency'])==len(computed['frequency']);assert all(abs(original['pattern'][k]-v)<=1e-12 for k,v in computed['pattern'].items());assert all(abs(a-b)<=1e-12 for a,b in zip(original['frequency'],computed['frequency']));length={}
 for k,v in original['pattern'].items():n=sum(map(int,k.split(','))) if k else 0;length[n]=length.get(n,0)+v
 allfeatures[c['id']]=dict(pattern=original['pattern'],frequency=original['frequency'],length=length,retained_pattern_tokens=computed['retained_pattern_tokens'],long_excluded=computed['long_excluded'])
configs={};matrices={};names=[z['name'] for z in rows];baseids=[z['truth'] for z in rows]
for view in VIEWS:
 reference=[allfeatures[f'REFERENCE__{view}__{i:03d}'] for i in range(len(rows))];query=[allfeatures[f'CAL__{view}__{i:03d}'] for i in range(len(rows))];scores=score_matrices(query,reference)
 for method in METHODS:
  matrix=scores[method];matrices[view+'__'+method]=matrix;records=[];field='frequency' if method=='ORIGINAL_FREQUENCY' else 'pattern'
  for i,z in enumerate(rows):
   closed=decide(matrix[i],names,baseids);absent=decide(matrix[i],names,baseids,z['truth']);reasons=[]
   if z['CAL_status']!='strict_UTF8_pass':reasons.append('strict_UTF8_fail')
   if len(z['CAL_views'][view])<100:reasons.append('query_under100tokens')
   if not query[i][field]:reasons.append('empty_query_features')
   if not any(x[field] for x,b in zip(reference,baseids) if b==z['truth']):reasons.append('no_nonempty_own_group_reference')
   if not closed['scorable']:reasons.append('no_finite_closed_distance')
   if not absent['scorable']:reasons.append('no_finite_absent_distance')
   truevals=[float(v) for v,b in zip(matrix[i],baseids) if b==z['truth'] and math.isfinite(v)];true_min=min(truevals) if truevals else None;rank=1+sum(float(v)<true_min-1e-12 for v in matrix[i] if math.isfinite(v)) if true_min is not None else None;records.append(dict(name=z['name'],truth=z['truth'],query_tokens=len(z['CAL_views'][view]),closed=closed,absent=absent,true_group_minimum=true_min,strict_reference_rank=true_min is not None and rank or None,eligibility_reasons=reasons))
  key=view+'__'+method;configs[key]=dict(view=view,method=method,summary=summarize(records),rows=records);print(dict(configuration=key,summary=configs[key]['summary'],seconds=time.perf_counter()-start),flush=True);assert time.perf_counter()-start<1800
native_verified_npz(O/'score_matrices.npz',matrices);dump(O/'configurations.json',configs);agreement=[]
for view in VIEWS:
 a=configs[view+'__ORIGINAL_PATTERN']['rows'];b=configs[view+'__LENGTH_ONLY']['rows'];agreement.append(dict(view=view,nominal_queries=len(rows),same_unique=sum(x['closed']['prediction'] is not None and x['closed']['prediction']==y['closed']['prediction'] for x,y in zip(a,b)),both_unresolved=sum(x['closed']['prediction'] is None and y['closed']['prediction'] is None for x,y in zip(a,b)),pattern_correct_length_wrong=sum(x['closed']['prediction']==x['truth'] and y['closed']['prediction']!=y['truth'] for x,y in zip(a,b)),length_correct_pattern_wrong=sum(y['closed']['prediction']==y['truth'] and x['closed']['prediction']!=x['truth'] for x,y in zip(a,b))))
dump(O/'summary.json',dict(nominal_members=len(rows),literal_base_ids=len(set(baseids)),source_strict_CAL_decoding_pass=sum(z['CAL_status']=='strict_UTF8_pass' for z in rows),configurations={k:v['summary'] for k,v in configs.items()},pattern_length_agreement=agreement,primary=view if False else 'LETTER_RUN_NFC_LOWER__ORIGINAL_PATTERN',primary_nominal80percent_gate_pass=configs['LETTER_RUN_NFC_LOWER__ORIGINAL_PATTERN']['summary']['nominal80percent_gate_pass'],primary_absence_gate_pass=configs['LETTER_RUN_NFC_LOWER__ORIGINAL_PATTERN']['summary']['absence_gate_pass'],feature_cases=len(allfeatures),score_values=sum(v.size for v in matrices.values()),FINAL_or_native_exposed=False,original2016_replication=False,seconds=time.perf_counter()-start));dump(O/'runtime_manifest.json',dict(hashes={p.as_posix():sha(p) for p in runtime.rglob('*') if p.is_file()},original_module_sha256=sha('data/interim/E060_runtime/ProbDist.pm')));print(dict(status='complete_pending_independent_verification',seconds=time.perf_counter()-start))
