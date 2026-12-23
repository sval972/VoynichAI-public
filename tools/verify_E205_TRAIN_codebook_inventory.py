"""E205 independent literal dictionaries, substring reading graph, native role/row preservation and fixed permutations."""
from pathlib import Path
import sys,json,gzip,time,unittest,hashlib,random
from collections import defaultdict,Counter
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E205/v1');r=load('data/metadata/E205_preregistration.json');assert not (O/'validation.json').exists();start=time.perf_counter()
for group in ('inputs','code'):
 for p,h in r[group].items():assert sha(p)==h
q=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_reading_graph','tests.test_E205_codebook_contract']));assert q.wasSuccessful() and q.testsRun==37
active=tuple(chr(i) for i in range(97,123) if chr(i) not in ('j','k','w'));reverse_labels={a:b for a,b in zip(active,active[::-1])};u=[json.loads(x) for x in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf8').splitlines()];b=[json.loads(x) for x in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf8').splitlines()];sets={k:defaultdict(set) for k in ('v1','v2')};variants={k:defaultdict(list) for k in sets}
for x in u:
 if x['active']:
  for model in sets:sets[model][x['ciphertext']].add(x['plaintext']);variants[model][x['ciphertext']].append(dict(plaintext=x['plaintext'],codes=[x['code']]))
for x in b:
 if not x['active']:continue
 for model,allowed in [('v1',x['v1_accepted']),('v2',x['v2_safe'])]:
  if allowed:sets[model][x['ciphertext']].add(x['plaintext']);variants[model][x['ciphertext']].append(dict(plaintext=x['plaintext'],codes=[x['prefix_code'],x['suffix_code']]))
books={m:{g:sorted(plains) for g,plains in sorted(values.items())} for m,values in sets.items()};permuted={m:{g:sorted({''.join(reverse_labels[c] for c in p) for p in plains}) for g,plains in values.items()} for m,values in books.items()};assert load(O/'codebooks.json')==dict(author_labels=books,reversed_labels=permuted,raw_code_variants={m:dict(v) for m,v in variants.items()},scope='ARTIFICIAL_CIPHER_LABELS_NOT_NATIVE_TRANSLATIONS',unrestricted_concatenation_overapproximates_source=True)
SUMMARY_FIELDS=('ciphertext','paths','minimum_components','maximum_components','minimum_plaintext_length','maximum_plaintext_length','lexical_minimum','lexical_maximum','supported','readable_nonempty','unique_plaintext')
def reference(text,book):
 n=len(text);edges=[[] for _ in range(n+1)]
 for i in range(n):
  for j in range(i+1,n+1):
   for label in book.get(text[i:j],()):edges[i].append((j,label))
 counts=[0]*(n+1);counts[n]=1;lo=[None]*(n+1);hi=[None]*(n+1);lo[n]=hi[n]='';minc=[None]*(n+1);maxc=[None]*(n+1);minl=[None]*(n+1);maxl=[None]*(n+1);minc[n]=maxc[n]=minl[n]=maxl[n]=0
 for i in range(n-1,-1,-1):
  viable=[(j,p) for j,p in edges[i] if counts[j]];counts[i]=sum(counts[j] for j,p in viable)
  if viable:lo[i]=min(p+lo[j] for j,p in viable);hi[i]=max(p+hi[j] for j,p in viable);minc[i]=min(minc[j]+1 for j,p in viable);maxc[i]=max(maxc[j]+1 for j,p in viable);minl[i]=min(minl[j]+len(p) for j,p in viable);maxl[i]=max(maxl[j]+len(p) for j,p in viable)
 forward=[0]*(n+1);forward[0]=1
 for i in range(n):
  for j,p in edges[i]:forward[j]+=forward[i]
 assert forward[-1]==counts[0];nodes=[dict(paths=counts[i],minimum_components=minc[i],maximum_components=maxc[i],minimum_plaintext_length=minl[i],maximum_plaintext_length=maxl[i],lexical_minimum=lo[i],lexical_maximum=hi[i]) for i in range(n+1)];result=dict(ciphertext=text,**nodes[0],supported=counts[0]>0,readable_nonempty=bool(text) and counts[0]>0,unique_plaintext=counts[0]>0 and lo[0]==hi[0],node_states=nodes,forward_path_counts=forward,edges=[dict(start=i,end=j,plaintext=p,active=bool(forward[i] and counts[j])) for i in range(n) for j,p in edges[i]]);return result

def invariant(a,b):
 keys=[k for k in SUMMARY_FIELDS if k not in ('lexical_minimum','lexical_maximum')];assert all(a[k]==b[k] for k in keys) and a['forward_path_counts']==b['forward_path_counts'];assert len(a['node_states'])==len(b['node_states'])
 for x,y in zip(a['node_states'],b['node_states']):assert all(x[k]==y[k] for k in ('paths','minimum_components','maximum_components','minimum_plaintext_length','maximum_plaintext_length')) and (x['lexical_minimum']==x['lexical_maximum'])==(y['lexical_minimum']==y['lexical_maximum'])
 assert sorted((e['start'],e['end'],''.join(reverse_labels[c] for c in e['plaintext']),e['active']) for e in a['edges'])==sorted((e['start'],e['end'],e['plaintext'],e['active']) for e in b['edges'])

def compact(x):return {k:x[k] for k in SUMMARY_FIELDS}
controls=load('results/E202/v1/fixtures.json');c=0
with gzip.open(O/'source_controls.jsonl.gz','rt',encoding='utf8') as stream:
 for i,x in enumerate(controls):
  for model in books:
   for kind,text in [('positive',x['ciphertext']),('snowman',x['ciphertext'][:len(x['ciphertext'])//2]+'☃'+x['ciphertext'][len(x['ciphertext'])//2:])]:
    saved=json.loads(next(stream));orig=reference(text,books[model]);rev=reference(text,permuted[model]);invariant(orig,rev)
    if kind=='positive':assert x['plaintext'] in books[model][text] and any(e['start']==0 and e['end']==len(text) and e['plaintext']==x['plaintext'] and e['active'] for e in orig['edges'])
    else:assert orig['paths']==rev['paths']==0
    assert saved==dict(fixture=i,model=model,kind=kind,author_graph=orig,reversed_graph=rev,correctness_pass=True,label_invariance_pass=True);c+=1
 assert not stream.read()
assert c==2668 and load(O/'source_control_summary.json')==dict(status='pass',base_dictionary_cases=c,graph_cases=2*c,all667ordinary_source_paths_present_both_books=True,all667snowman_queries_refused_both_books=True,label_invariance_all=True,native_opened_for_controls=False)
# Native text roles independently validated; original extra fields retained, never parsed globally.
VIEWS=tuple(w+'_'+p for w in ('ZL','IT') for p in ('strict-v1','uncertain-split-v1','uncertain-join-v1'));SEEDS=list(range(205003,205022));split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];views={};aliases={};canon={}
def fingerprint(rows):
 keys=('page','folio_group','fold','locus_id','token_index','token','length');data=[{k:x[k] for k in keys} for x in rows];return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
for view in VIEWS:
 path=f'results/E180/v1/{view}/token_predictions.jsonl.gz'
 with gzip.open(path,'rt',encoding='utf8') as stream:rows=[json.loads(x) for x in stream]
 assert 1<=len(rows)<=100000;last=None;seen_lines=set();nextidx=0
 for row in rows:
  group=row['folio_group'];page=row['page'];line=row['locus_id'];word=row['token'];assert group in split and split[group]['split']=='train' and page in split[group]['pages'] and type(row['fold']) is int and row['fold']==folds[group];assert isinstance(word,str) and 1<=len(word)<=256 and type(row['length']) is int and row['length']==len(word);assert isinstance(line,str) and line.startswith(page+'.') and type(row['token_index']) is int and 0<=row['token_index']<512
  if line!=last:assert line not in seen_lines;seen_lines.add(line);last=line;nextidx=0
  assert row['token_index']==nextidx;nextidx+=1
 digest=fingerprint(rows);aliases[view]=canon.get(digest);canon.setdefault(digest,view);views[view]=rows
words=sorted(set(x['token'] for rows in views.values() for x in rows));assert words==load(O/'unique_words.json');wordids={w:i for i,w in enumerate(words)};baseline={m:{} for m in books};native_checks=0
with gzip.open(O/'native_baseline_graphs.jsonl.gz','rt',encoding='utf8') as stream:
 for i,word in enumerate(words):
  for model in books:
   orig=reference(word,books[model]);rev=reference(word,permuted[model]);invariant(orig,rev);baseline[model][word]=compact(orig);native_checks+=1
   for label,z in [('author',orig),('reversed',rev)]:assert json.loads(next(stream))==dict(word_id=i,model=model,labels=label,graph_id=f'{model}_{label}_{i}',scope='HYPOTHETICAL_LABELS_NOT_TRANSLATION',result=z)
  if (i+1)%512==0:
   elapsed=time.perf_counter()-start;dump(O/'verification_progress.json',dict(stage='baseline',words=i+1,total=len(words),seconds=elapsed));print(load(O/'verification_progress.json'),flush=True)
   if elapsed>1200:dump(O/'verification_incomplete.json',dict(stage='baseline',words=i+1,seconds=elapsed));sys.exit(2)
 assert not stream.read()
for view,rows in views.items():
 with gzip.open(O/(view+'_original_row_references.jsonl.gz'),'rt',encoding='utf8') as stream:
  for i,row in enumerate(rows):assert json.loads(next(stream))==dict(source_archive=f'results/E180/v1/{view}/token_predictions.jsonl.gz',source_archive_sha256=r['inputs'][f'results/E180/v1/{view}/token_predictions.jsonl.gz'],row_index=i,input_row=row,word_id=wordids[row['token']],graph_ids={m+'_'+label:f'{m}_{label}_{wordids[row["token"]]}' for m in books for label in ('author','reversed')})
  assert not stream.read()

def aggregate(rows,lookup):
 values=[lookup[x['token']] for x in rows];hist=Counter(str(z['minimum_components']) if z['supported'] else 'unknown' for z in values);ph=Counter(str(z['paths']) for z in values);return dict(occurrences=len(rows),supported_tokens=sum(z['supported'] for z in values),one_component_tokens=sum(z['supported'] and z['minimum_components']==1 for z in values),at_most_two_component_tokens=sum(z['supported'] and z['minimum_components']<=2 for z in values),unparseable_tokens=sum(not z['supported'] for z in values),unique_plaintext_supported_tokens=sum(z['supported'] and z['unique_plaintext'] for z in values),ambiguous_plaintext_supported_tokens=sum(z['supported'] and not z['unique_plaintext'] for z in values),minimum_components_sum_on_supported=sum(z['minimum_components'] or 0 for z in values),types=len({x['token'] for x in rows}),minimum_component_histogram=dict(sorted(hist.items())),labeled_path_count_histogram=dict(sorted(ph.items(),key=lambda x:int(x[0]))))
view_info={v:dict(layout_sha256=fingerprint(rows),calculation_alias=aliases[v],source_archive=f'results/E180/v1/{v}/token_predictions.jsonl.gz',occurrences=len(rows),physical_groups=len({x['folio_group'] for x in rows}),pages=len({x['page'] for x in rows}),models={m:aggregate(rows,baseline[m]) for m in books}) for v,rows in views.items()};groups={};lengths={}
for v,rows in views.items():
 bygroup=defaultdict(list);bylength=defaultdict(list)
 for x in rows:bygroup[x['folio_group']].append(x);bylength[x['length']].append(x)
 groups[v]={g:{m:aggregate(bygroup[g],baseline[m]) for m in books} for g in sorted(k for k,z in split.items() if z['split']=='train')};lengths[v]={str(L):{m:aggregate(bylength[L],baseline[m]) for m in books} for L in sorted(bylength)}
assert groups==load(O/'group_summary.json') and lengths==load(O/'length_summary.json');permutation_summaries={};permutation_checks=0
with gzip.open(O/'permuted_word_scores.jsonl.gz','rt',encoding='utf8') as stream:
 for seed in SEEDS:
  lookup={m:{} for m in books}
  for i,word in enumerate(words):
   rng=random.Random(int.from_bytes(hashlib.sha256(('E205|'+str(seed)+'|'+word).encode('utf8')).digest(),'big'));letters=list(word);rng.shuffle(letters);token=''.join(letters);assert Counter(token)==Counter(word) and len(token)==len(word)
   for model in books:
    orig=reference(token,books[model]);rev=reference(token,permuted[model]);invariant(orig,rev);lookup[model][word]=compact(orig);permutation_checks+=1;expected=dict(word_id=i,seed=seed,model=model,permuted_token=token,unchanged=token==word,codepoint_multiset_preserved=True,author_summary=compact(orig),reversed_summary=compact(rev),label_invariance_pass=True);assert json.loads(next(stream))==expected
   if (i+1)%512==0:
    elapsed=time.perf_counter()-start;dump(O/'verification_progress.json',dict(stage='permutations',seed=seed,words=i+1,total=len(words),seconds=elapsed));print(load(O/'verification_progress.json'),flush=True)
    if elapsed>1200:dump(O/'verification_incomplete.json',dict(stage='permutations',seed=seed,words=i+1,seconds=elapsed));sys.exit(2)
  permutation_summaries[str(seed)]={v:{m:aggregate(rows,lookup[m]) for m in books} for v,rows in views.items()};print(dict(verified_seed=seed,seconds=time.perf_counter()-start),flush=True)
 assert not stream.read()
assert permutation_summaries==load(O/'permutation_summaries.json');native_gates={m:all(view_info[v]['models'][m]['supported_tokens']==len(views[v]) for v in VIEWS) for m in books};order={v:{m:dict(original_supported=view_info[v]['models'][m]['supported_tokens'],sum19_permuted_supported=sum(permutation_summaries[str(seed)][v][m]['supported_tokens'] for seed in SEEDS),permutations=19,original_exceeds_mean=view_info[v]['models'][m]['supported_tokens']*19>sum(permutation_summaries[str(seed)][v][m]['supported_tokens'] for seed in SEEDS),descriptive_not_pvalue=True) for m in books} for v in VIEWS};expected=dict(views=view_info,unique_literal_words=len(words),distinct_layout_calculations=len(canon),source_control_cases=2668,native_baseline_graphs=4*len(words),native_label_invariance_comparisons=native_checks,permuted_word_model_cases=19*2*len(words),permuted_label_invariance_comparisons=permutation_checks,strict_exact_codebook_gates=native_gates,order_questions=order,all_order_questions_pass=all(z['original_exceeds_mean'] for ms in order.values() for z in ms.values()),source_labels_not_native_translation=True,unrestricted_codebook_overapproximation=True,TRAIN_archive_only=True,CAL_FINAL_global_native_parser_used=False);assert expected==load(O/'summary.json');exposure=load(O/'actual_exposure.json');assert exposure==dict(scope='six prior sealed E180 TRAINtoken archives only',all_original_rows_retained=True,physical_groups=sorted({x['folio_group'] for rows in views.values() for x in rows}),original_roles_unchanged=True,CAL_FINAL_native_global_parse=False);prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=37,source_control_cases=2668,source_graphs=5336,unique_words=len(words),native_full_graphs=4*len(words),native_original_rows=sum(len(x) for x in views.values()),distinct_layouts=len(canon),all_original_fields_order_roles_retained=True,permuted_word_model_cases=19*2*len(words),independent_direct_substring_graph_arithmetic=True,all_label_invariance_comparisons=native_checks+permutation_checks+2668,all_group_length_control_counts_and_predicates_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-start,CAL_FINAL_global_native_parser_used=False));print(load(O/'validation.json'))
