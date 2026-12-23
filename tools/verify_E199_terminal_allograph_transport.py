"""E199 separate codepoint segmentation/counting and scalar ranking audit."""
from pathlib import Path
import sys,time,math,json,gzip,unicodedata,itertools,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E199/v1');SCENARIOS=('MONO','TOP5_QUERY_ONLY','ALL_QUERY_ONLY','TOP5_BOTH','ALL_BOTH');METHODS=('ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY');start=time.perf_counter()

def count_features(words):
 pc={};cc={};lc={};long=0
 for word in words:
  counts={}
  for x in word:counts[x]=counts.get(x,0)+1;cc[x]=cc.get(x,0)+1
  if len(word)>50:long+=1;continue
  key=','.join(str(x) for x in sorted(counts.values(),reverse=True));pc[key]=pc.get(key,0)+1;lc[len(word)]=lc.get(len(word),0)+1
 N=sum(pc.values());C=sum(cc.values());return dict(pattern={k:v/N for k,v in pc.items()},frequency=[v/C for v in sorted(cc.values(),reverse=True)],length={k:v/N for k,v in lc.items()},retained_pattern_tokens=N,long_excluded=long,integer_pattern=pc,integer_character=cc,integer_length=lc)

def encode(words,selected):return [list(w[:-1])+[-w[-1] if selected is None or w[-1] in selected else w[-1]] for w in words]

def audit(original,transformed,selected):
 marked=changed=retained=0
 for a,b in zip(original,transformed):
  assert [abs(x) for x in b]==list(a) and not any(x<0 for x in b[:-1]);flag=selected is None or a[-1] in selected;assert (b[-1]<0)==flag;ca={};cb={}
  for x in a:ca[x]=ca.get(x,0)+1
  for x in b:cb[x]=cb.get(x,0)+1
  delta=sorted(ca.values())!=sorted(cb.values());assert delta==(flag and a[-1] in a[:-1]);marked+=flag;changed+=delta;retained+=delta and len(a)<=50
 return dict(words=len(original),marked_words=marked,changed_pattern_words=changed,changed_retained_pattern_words=retained,all_negative_symbols_terminal=True,exact_inverse=True)

def qualify():
 from src.statistics.terminal_allograph_transport import encode_words,exact_features,change_audit
 n=0
 for length in range(1,6):
  for w in itertools.product((1,2,3),repeat=length):
   for flags in itertools.product((0,1),repeat=3):
    selection=[x for x,f in zip((1,2,3),flags) if f];a=encode([w],selection);assert a==encode_words([w],selection);assert count_features(a)==exact_features(a);assert audit([w],a,selection)==change_audit([w],a,selection);n+=1
 return n
if '--qualification-only' in sys.argv:
 assert not (O/'qualification_validation.json').exists();r=load('data/metadata/E199_preregistration.json')
 for p,h in r['code'].items():assert sha(p)==h,p
 n=qualify();assert n==2904;dump(O/'qualification_validation.json',dict(status='pass',verifier_sha256=sha(__file__),small_word_subset_cases=n,source_features_not_accessed=True,seconds=time.perf_counter()-start));print(load(O/'qualification_validation.json'));sys.exit(0)
assert not (O/'validation.json').exists() and not (O/'incomplete.json').exists();r=load('data/metadata/E199_preregistration.json')
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];q=load(O/'qualification_validation.json');assert q['status']=='pass' and q['verifier_sha256']==sha(__file__) and qualify()==2904;t=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert t.returncode==0 and 'Ran 45 tests' in t.stderr;prior=prior_checks();old=[json.loads(line) for line in gzip.decompress(Path('results/E193/v1/reference_records.jsonl.gz').read_bytes()).decode('utf8').splitlines()];rows=[json.loads(line) for line in gzip.decompress((O/'corpus_rows.jsonl.gz').read_bytes()).decode('utf8').splitlines()];features=load(O/'features.json');ledger=[];F={s:dict(reference=[],query=[]) for s in SCENARIOS};maxoldlength=0
for i,(z,saved) in enumerate(zip(old,rows)):
 text=z['reference_decoding']['DOCUMENTARY_HEADER_REFERENCE']['text']+z['reference_decoding']['REFERENCE_TRAIN']['text'];normalized=unicodedata.normalize('NFC',text).lower();words=[];word=[]
 for char in normalized:
  cat=unicodedata.category(char)
  if cat.startswith('L') or cat.startswith('M') and word:word.append(ord(char)+1)
  elif word:words.append(word);word=[]
 if word:words.append(word)
 cut=(len(words)*75)//100;ref=words[:cut];query=words[cut:];counts={}
 for w in ref:
  for x in w:counts[x]=counts.get(x,0)+1
 top5=sorted(counts,key=lambda x:(-counts[x],x))[:5];scenarios={};audits={}
 for scenario in SCENARIOS:
  selectionR=top5 if scenario=='TOP5_BOTH' else None if scenario=='ALL_BOTH' else [];selectionQ=[] if scenario=='MONO' else top5 if scenario.startswith('TOP5') else None;a=encode(ref,selectionR);b=encode(query,selectionQ);scenarios[scenario]=dict(reference=a,query=b);audits[scenario]={}
  for role,original,v,selection in [('reference',ref,a,selectionR),('query',query,b,selectionQ)]:
   auditrow=audit(original,v,selection);computed=count_features(v);F[scenario][role].append(computed);audits[scenario][role]=auditrow;assert json.loads(json.dumps(computed))==features[scenario][role][i];base=count_features(original);assert computed['integer_length']==base['integer_length'];assert (computed['integer_pattern']!=base['integer_pattern'])==(auditrow['changed_retained_pattern_words']>0)
  if scenario=='MONO':
   # Original equation's length sums normalized pattern masses; changed arithmetic is bounded.
   for role,seq in [('reference',ref),('query',query)]:
    computed=count_features(seq);length={}
    for k,v in computed['pattern'].items():n=sum(map(int,k.split(',')));length[n]=length.get(n,0)+v
    difference=max((abs(length.get(k,0)-computed['length'].get(k,0)) for k in set(length)|set(computed['length'])),default=0);assert difference<=2e-15;maxoldlength=max(maxoldlength,difference)
 expected=dict(member_index=i,name=z['name'],truth=z['literal_base_id'],literal_variant_suffix=z['literal_variant_suffix'],allowed_prefix_sha256=__import__('hashlib').sha256(text.encode('utf8')).hexdigest(),allowed_word_count=len(words),reference_word_range=[0,cut],query_word_range=[cut,len(words)],reference_plain=ref,query_plain=query,top5_selection=top5,scenarios=scenarios,audits=audits,CAL_FINAL_or_native_used=False);assert saved==expected;ledger.append({k:expected[k] for k in ('member_index','name','truth','allowed_prefix_sha256','allowed_word_count','reference_word_range','query_word_range','top5_selection')})
assert len(rows)==388 and load(O/'role_ledger.json')==ledger;names=[z['name'] for z in rows];bases=[z['truth'] for z in rows]

def affinity(a,b,method):
 if method=='ORIGINAL_FREQUENCY':return math.fsum(math.sqrt(x*y) for x,y in zip(a['frequency'],b['frequency']))
 field='pattern' if method=='ORIGINAL_PATTERN' else 'length';return math.fsum(math.sqrt(a[field][k]*b[field][k]) for k in sorted(set(a[field])&set(b[field])))

def decision(values):
 eligible=[(i,x) for i,x in enumerate(values) if math.isfinite(x)]
 if not eligible:return dict(scorable=False,minimum=None,nearest_documents=[],nearest_base_ids=[],prediction=None)
 low=min(x for i,x in eligible);ids=[i for i,x in eligible if abs(x-low)<=1e-12];groups=sorted(set(bases[i] for i in ids));return dict(scorable=True,minimum=low,nearest_documents=[names[i] for i in ids],nearest_base_ids=groups,prediction=groups[0] if len(groups)==1 else None)
import numpy as np
matrices=np.load(O/'score_matrices.npz',allow_pickle=False);configs=load(O/'configurations.json');maxdelta=0.;checked=0
for scenario in SCENARIOS:
 for method in METHODS:
  key=scenario+'__'+method;A=matrices[key];assert A.shape==(388,388);records=[]
  for i,z in enumerate(rows):
   ds=[]
   for j in range(388):
    c=affinity(F[scenario]['query'][i],F[scenario]['reference'][j],method);value=-math.log(c) if c>0 else math.inf;saved=float(A[i,j]);assert math.isinf(value)==math.isinf(saved);delta=abs(value-saved) if math.isfinite(value) else 0;assert delta<=2e-12;maxdelta=max(maxdelta,delta);checked+=1;ds.append(value)
   d=decision(ds);stored=configs[key]['rows'][i]['decision'];assert {k:v for k,v in d.items() if k!='minimum'}=={k:v for k,v in stored.items() if k!='minimum'};assert d['minimum'] is None and stored['minimum'] is None or d['minimum'] is not None and abs(d['minimum']-stored['minimum'])<=2e-12;records.append(dict(name=z['name'],truth=z['truth'],query_tokens=len(z['query_plain']),decision=stored,correct=d['prediction']==z['truth']))
  assert records==configs[key]['rows'];groups=sorted(set(bases));correct=sum(z['correct'] for z in records);summary=dict(nominal_queries=388,scorable_queries=sum(z['decision']['scorable'] for z in records),correct_base_ID_queries=correct,nominal_accuracy=correct/388,equal_base_ID_macro_accuracy=sum(sum(z['correct'] for z in records if z['truth']==g)/sum(z['truth']==g for z in records) for g in groups)/len(groups),unresolved_scorable=sum(z['decision']['scorable'] and z['decision']['prediction'] is None for z in records));assert configs[key]['summary']==summary
  print(dict(configuration=key,scores_verified=checked,maximum_difference=maxdelta,seconds=time.perf_counter()-start),flush=True)
 if scenario!='MONO':np.testing.assert_array_equal(matrices[scenario+'__LENGTH_ONLY'],matrices['MONO__LENGTH_ONLY'])
assert set(matrices.files)==set(configs) and checked==2258160;s=load(O/'summary.json');assert s['maximum_baseline_length_equation_difference']==maxoldlength and not s['CAL_FINAL_native_used'];counts={scenario:configs[scenario+'__ORIGINAL_PATTERN']['summary']['correct_base_ID_queries'] for scenario in SCENARIOS};assert s['primary_ALL_query_pattern_degrades']==(counts['ALL_QUERY_ONLY']<counts['MONO']) and s['secondary_TOP5_query_pattern_degrades']==(counts['TOP5_QUERY_ONLY']<counts['MONO']) and s['secondary_ALL_both_pattern_restores']==(counts['ALL_BOTH']>counts['ALL_QUERY_ONLY']);assert s['scenarios']=={k:v['summary'] for k,v in configs.items()};paired=[]
for scenario in SCENARIOS[1:]:
 for method in METHODS:
  a=configs['MONO__'+method]['rows'];b=configs[scenario+'__'+method]['rows'];paired.append(dict(scenario=scenario,method=method,baseline_correct_changed_wrong=sum(x['correct'] and not y['correct'] for x,y in zip(a,b)),baseline_wrong_changed_correct=sum(not x['correct'] and y['correct'] for x,y in zip(a,b)),same_unique_prediction=sum(x['decision']['prediction'] is not None and x['decision']['prediction']==y['decision']['prediction'] for x,y in zip(a,b))))
assert paired==s['paired_correctness_changes'];dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=45,exhaustive_smallword_subset_cases=2904,reference_only_members=388,encoded_role_feature_cases=3880,scalar_scores_verified=checked,configuration_summaries_verified=15,paired_comparisons_verified=12,maximum_scalar_difference=maxdelta,bit_exact_length_matrices=5,independent_codepoint_segmentation_encoding_integer_counts=True,all_source_selections_and_role_ranges_exact=True,prior_unique_hash_checks=len(prior),CAL_FINAL_native_used=False,seconds=time.perf_counter()-start));print(load(O/'validation.json'))
