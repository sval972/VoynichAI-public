from pathlib import Path
import sys,math,time,gzip,json,hashlib,unicodedata,subprocess
from collections import Counter
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E194/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E194_preregistration.json');start=time.perf_counter()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];q=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert q.returncode==0 and 'Ran '+str(r['fixture_tests'])+' tests' in q.stderr;raw=Path('data/raw/E192_seedling_archive/udhr_unicode_pre2016.tar').read_bytes();inv=load('results/E192/v2/member_inventory.json')['regular_members'];roles=load('results/E193/v1/role_manifest.json')['member_roles'];savedrows=[json.loads(t) for t in gzip.decompress((O/'corpus_records.jsonl.gz').read_bytes()).decode('utf8').splitlines()];ledger=load(O/'input_ledger.json');module=load(O/'module_features.json');names=[];baseids=[];features={};expectedrows=[];VIEWS=('LITERAL_WS','LETTER_RUN_NFC_LOWER');METHODS=('ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY')
def tokenize(text):
 nfc=unicodedata.normalize('NFC',text);nt=nfc.lower();literal=[];letters=[];i=0
 while i<len(text):
  if text[i].isspace():i+=1;continue
  j=i+1
  while j<len(text) and not text[j].isspace():j+=1
  literal.append(text[i:j]);i=j
 i=0;orphan=0
 while i<len(nt):
  k=unicodedata.category(nt[i])[0]
  if k!='L':orphan+=k=='M';i+=1;continue
  j=i+1
  while j<len(nt) and unicodedata.category(nt[j])[0] in ('L','M'):j+=1
  letters.append(nt[i:j]);i=j
 return dict(LITERAL_WS=literal,LETTER_RUN_NFC_LOWER=letters),dict(NFC_changes=nfc!=text,lowercase_changes=nt!=nfc,orphan_mark_count=orphan,reference_codepoints=len(text),normalized_codepoints=len(nt))
for i,(z,m) in enumerate(zip(roles,inv)):
 payload=raw[m['payload_offset']:m['payload_offset']+m['size']];assert hashlib.sha256(payload).hexdigest()==z['payload_sha256'];rr=z['role_allocation']['roles'];ref=payload[rr[0]['start_byte']:rr[1]['end_byte']].decode('utf8');rv,ra=tokenize(ref);a=rr[2];b=payload[a['start_byte']:a['end_byte']];assert hashlib.sha256(b).hexdigest()==a['sha256']
 try:t=b.decode('utf8');assert t.encode('utf8')==b;cv,ca=tokenize(t);status='strict_UTF8_pass';error=None
 except UnicodeDecodeError as e:t=None;cv={v:[] for v in VIEWS};ca=None;status='strict_UTF8_fail';error=dict(start=e.start,end=e.end,reason=e.reason)
 record=dict(member_index=i,name=z['name'],truth=z['literal_base_id'],literal_variant_suffix=z['literal_variant_suffix'],reference_text=ref,reference_views=rv,reference_audit=ra,CAL_status=status,CAL_error=error,CAL_text=t,CAL_views=cv,CAL_audit=ca,CAL_role_sha256=a['sha256'],FINAL_decoded=False);assert savedrows[i]==record;expectedrows.append(record);names.append(record['name']);baseids.append(record['truth'])
 for role,views in [('REFERENCE',rv),('CAL',cv)]:
  for view,words in views.items():
   cid=f'{role}__{view}__{i:03d}';item=next(x for x in ledger if x['id']==cid);serialization=(' '.join(words)+'\n').encode('utf8');assert Path(item['path']).read_bytes()==serialization and sha(item['path'])==item['sha256'];assert item['tokens']==len(words) and item['longer_than50']==sum(len(w)>50 for w in words);pc={};cc={}
   for w in words:
    for c in w:cc[c]=cc.get(c,0)+1
    if len(w)>50:continue
    wc={}
    for c in w:wc[c]=wc.get(c,0)+1
    key=','.join(str(x) for x in sorted(wc.values(),reverse=True));pc[key]=pc.get(key,0)+1
   ntokens=sum(pc.values());nchars=sum(cc.values());pdist={k:v/ntokens for k,v in pc.items()};freq=[x/nchars for x in sorted(cc.values(),reverse=True)];length={}
   for k,v in pdist.items():n=sum(map(int,k.split(','))) if k else 0;length[n]=length.get(n,0)+v
   assert set(pdist)==set(module[cid]['pattern']) and len(freq)==len(module[cid]['frequency']);assert all(abs(v-module[cid]['pattern'][k])<=1e-12 for k,v in pdist.items()) and all(abs(a-b)<=1e-12 for a,b in zip(freq,module[cid]['frequency']));features[cid]=dict(pattern=pdist,frequency=freq,length=length)
assert len(expectedrows)==len(savedrows)==388 and len(features)==len(ledger)==1552;matrices=np.load(O/'score_matrices.npz',allow_pickle=False);configs=load(O/'configurations.json');expectedconfigs={};maxdiff=0.;pairchecks=0

def decision(values,excluded=None):
 eligible=[i for i in range(len(values)) if math.isfinite(values[i]) and baseids[i]!=excluded]
 if not eligible:return dict(scorable=False,minimum=None,nearest_documents=[],nearest_base_ids=[],prediction=None)
 low=min(values[i] for i in eligible);closest=[i for i in eligible if abs(values[i]-low)<=1e-12];ids=sorted({baseids[i] for i in closest});return dict(scorable=True,minimum=low,nearest_documents=[names[i] for i in closest],nearest_base_ids=ids,prediction=ids[0] if len(ids)==1 else None)
def compare_decision(a,b):
 assert {k:v for k,v in a.items() if k!='minimum'}=={k:v for k,v in b.items() if k!='minimum'}
 assert a['minimum'] is b['minimum'] is None or a['minimum'] is not None and b['minimum'] is not None and abs(a['minimum']-b['minimum'])<=1e-12

def summary(records):
 ok=[x for x in records if not x['eligibility_reasons']];correct=sum(x['closed']['prediction']==x['truth'] for x in records);hi=max((x['closed']['minimum'] for x in ok),default=None);lo=min((x['absent']['minimum'] for x in ok),default=None);cv=len(ok)>=300;ac=bool(ok) and all(x['closed']['prediction']==x['truth'] for x in ok);sep=hi is not None and lo is not None and hi+1e-12<lo;gate=cv and ac and sep;groups=sorted(set(x['truth'] for x in records));macro=sum(sum(x['closed']['prediction']==g for x in records if x['truth']==g)/sum(x['truth']==g for x in records) for g in groups)/len(groups)
 return dict(nominal_queries=len(records),scorable_queries=sum(x['closed']['scorable'] for x in records),unique_correct_base_ID_queries=correct,nominal_accuracy=correct/len(records),unique_correct_document_queries=sum(x['name'] in x['closed']['nearest_documents'] and len(x['closed']['nearest_documents'])==1 for x in records),equal_base_ID_macro_accuracy=macro,eligible_queries=len(ok),absence_conjuncts=dict(at_least300eligible=cv,all_eligible_uniquely_correct=ac,strict_known_absent_separation=sep),max_known_minimum=hi,min_absent_minimum=lo,absence_gate_pass=gate,threshold=(hi+lo)/2 if gate else None,nominal80percent_gate_pass=correct/len(records)>=.8)
def compare_summary(a,b):
 for k,v in a.items():
  if isinstance(v,float):assert abs(v-b[k])<=1e-12,(k,v,b[k])
  else:assert v==b[k],(k,v,b[k])
for view in VIEWS:
 refs=[features[f'REFERENCE__{view}__{i:03d}'] for i in range(388)];queries=[features[f'CAL__{view}__{i:03d}'] for i in range(388)]
 for method in METHODS:
  key=view+'__'+method;saved=matrices[key];assert saved.shape==(388,388);field='frequency' if method=='ORIGINAL_FREQUENCY' else 'pattern' if method=='ORIGINAL_PATTERN' else 'length';rows=[]
  for i,q in enumerate(queries):
   values=[]
   for j,ref in enumerate(refs):
    if field=='frequency':bc=math.fsum(math.sqrt(a*b) for a,b in zip(q[field],ref[field]))
    else:bc=math.fsum(math.sqrt(v*ref[field].get(k,0)) for k,v in q[field].items())
    value=-math.log(bc) if bc else math.inf;values.append(value);pairchecks+=1
    if math.isfinite(value):assert math.isfinite(saved[i,j]);difference=abs(value-float(saved[i,j]));maxdiff=max(maxdiff,difference);assert difference<=1e-12,(key,i,j,value,float(saved[i,j]))
    else:assert math.isinf(saved[i,j]) and saved[i,j]>0
   z=expectedrows[i];closed=decision(values);absent=decision(values,z['truth']);reasons=[]
   if z['CAL_status']!='strict_UTF8_pass':reasons.append('strict_UTF8_fail')
   if len(z['CAL_views'][view])<100:reasons.append('query_under100tokens')
   if not q['frequency' if method=='ORIGINAL_FREQUENCY' else 'pattern']:reasons.append('empty_query_features')
   if not any(ref['frequency' if method=='ORIGINAL_FREQUENCY' else 'pattern'] for ref,b in zip(refs,baseids) if b==z['truth']):reasons.append('no_nonempty_own_group_reference')
   if not closed['scorable']:reasons.append('no_finite_closed_distance')
   if not absent['scorable']:reasons.append('no_finite_absent_distance')
   own=[v for v,b in zip(values,baseids) if b==z['truth'] and math.isfinite(v)];ownmin=min(own) if own else None;rank=1+sum(v<ownmin-1e-12 for v in values if math.isfinite(v)) if ownmin is not None else None;row=dict(name=z['name'],truth=z['truth'],query_tokens=len(z['CAL_views'][view]),closed=closed,absent=absent,true_group_minimum=ownmin,strict_reference_rank=rank,eligibility_reasons=reasons);original=configs[key]['rows'][i];compare_decision(closed,original['closed']);compare_decision(absent,original['absent']);assert {k:v for k,v in row.items() if k not in ('closed','absent','true_group_minimum')}=={k:v for k,v in original.items() if k not in ('closed','absent','true_group_minimum')};assert ownmin is original['true_group_minimum'] is None or ownmin is not None and abs(ownmin-original['true_group_minimum'])<=1e-12;rows.append(row)
   assert time.perf_counter()-start<1800
  expectedconfigs[key]=dict(view=view,method=method,summary=summary(rows),rows=rows);compare_summary(expectedconfigs[key]['summary'],configs[key]['summary']);print(dict(configuration=key,pairchecks=pairchecks,maxdifference=maxdiff,seconds=time.perf_counter()-start),flush=True)
summarysaved=load(O/'summary.json');assert summarysaved['nominal_members']==388 and summarysaved['literal_base_ids']==360 and summarysaved['feature_cases']==1552 and summarysaved['score_values']==pairchecks and not summarysaved['FINAL_or_native_exposed'] and not summarysaved['original2016_replication'];assert summarysaved['primary']=='LETTER_RUN_NFC_LOWER__ORIGINAL_PATTERN';assert summarysaved['source_strict_CAL_decoding_pass']==sum(x['CAL_status']=='strict_UTF8_pass' for x in expectedrows)
for key,c in expectedconfigs.items():compare_summary(c['summary'],summarysaved['configurations'][key])
agreement=[]
for view in VIEWS:
 a=expectedconfigs[view+'__ORIGINAL_PATTERN']['rows'];b=expectedconfigs[view+'__LENGTH_ONLY']['rows'];agreement.append(dict(view=view,nominal_queries=388,same_unique=sum(x['closed']['prediction'] is not None and x['closed']['prediction']==y['closed']['prediction'] for x,y in zip(a,b)),both_unresolved=sum(x['closed']['prediction'] is None and y['closed']['prediction'] is None for x,y in zip(a,b)),pattern_correct_length_wrong=sum(x['closed']['prediction']==x['truth'] and y['closed']['prediction']!=y['truth'] for x,y in zip(a,b)),length_correct_pattern_wrong=sum(y['closed']['prediction']==y['truth'] and x['closed']['prediction']!=x['truth'] for x,y in zip(a,b))))
assert agreement==summarysaved['pattern_length_agreement'];primary=expectedconfigs[summarysaved['primary']]['summary'];assert summarysaved['primary_nominal80percent_gate_pass']==primary['nominal80percent_gate_pass'] and summarysaved['primary_absence_gate_pass']==primary['absence_gate_pass'];runtime=load(O/'runtime_manifest.json')
for p,h in runtime['hashes'].items():assert sha(p)==h,p
assert load(O/'process.json')['returncode']==0;assert json.loads((O/'module.stdout').read_bytes())['features']==module;prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=r['fixture_tests'],member_rows_verified=388,feature_cases_verified=1552,serialized_inputs_verified=1552,independent_scalar_score_values=pairchecks,max_distance_difference=maxdiff,all_tie_eligibility_summary_predicates_verified=True,FINAL_or_native_exposed=False,seconds=time.perf_counter()-start,prior_unique_hash_checks=len(prior)));print(load(O/'validation.json'))
