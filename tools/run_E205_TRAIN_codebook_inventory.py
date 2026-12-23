"""E205 registered literal TRAIN syntax inventory; artifact letter labels are hypothetical, never translations."""
from pathlib import Path
import sys,json,gzip,time,unittest,hashlib
from collections import defaultdict
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E205_codebook_helpers import VIEWS,SEEDS,source_books,validate_rows,layout_fingerprint,permuted_word,label_permute,summary,assert_label_invariant,aggregate
from src.statistics.reading_graph import ReadingGraph
O=Path('results/E205/v1');r=load('data/metadata/E205_preregistration.json');assert not (O/'source_controls.jsonl.gz').exists()
for group in ('inputs','code'):
 for p,h in r[group].items():assert sha(p)==h
q=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_reading_graph','tests.test_E205_codebook_contract']));assert q.wasSuccessful() and q.testsRun==37
start=time.perf_counter();u=[json.loads(x) for x in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf8').splitlines()];b=[json.loads(x) for x in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf8').splitlines()];books,permuted,variants=source_books(u,b);graphs={(model,labels):ReadingGraph(books[model] if labels=='author' else permuted[model]) for model in books for labels in ('author','reversed')};dump(O/'codebooks.json',dict(author_labels=books,reversed_labels=permuted,raw_code_variants=variants,scope='ARTIFICIAL_CIPHER_LABELS_NOT_NATIVE_TRANSLATIONS',unrestricted_concatenation_overapproximates_source=True));fixtures=load('results/E202/v1/fixtures.json');assert len(fixtures)==667 and all('☃' not in g for book in books.values() for g in book);control_cases=0
with gzip.open(O/'source_controls.jsonl.gz','wt',encoding='utf8',compresslevel=6,newline='\n') as out:
 for i,x in enumerate(fixtures):
  for model in books:
   for kind,text in [('positive',x['ciphertext']),('snowman',x['ciphertext'][:len(x['ciphertext'])//2]+'☃'+x['ciphertext'][len(x['ciphertext'])//2:])]:
    orig=graphs[model,'author'].parse(text);rev=graphs[model,'reversed'].parse(text);assert_label_invariant(orig,rev)
    if kind=='positive':assert x['plaintext'] in books[model][text] and any(e['start']==0 and e['end']==len(text) and e['plaintext']==x['plaintext'] and e['active'] for e in orig['edges'])
    else:assert orig['paths']==rev['paths']==0
    out.write(json.dumps(dict(fixture=i,model=model,kind=kind,author_graph=orig,reversed_graph=rev,correctness_pass=True,label_invariance_pass=True),ensure_ascii=False,separators=(',',':'))+'\n');control_cases+=1
assert control_cases==2668;dump(O/'source_control_summary.json',dict(status='pass',base_dictionary_cases=control_cases,graph_cases=2*control_cases,all667ordinary_source_paths_present_both_books=True,all667snowman_queries_refused_both_books=True,label_invariance_all=True,native_opened_for_controls=False))
# Native archive text starts only after frozen scientific/source-control qualification.
folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');views={};aliases={};canon={}
for view in VIEWS:
 p=Path(f'results/E180/v1/{view}/token_predictions.jsonl.gz')
 with gzip.open(p,'rt',encoding='utf8') as f:rows=[json.loads(line) for line in f]
 validate_rows(rows,split,folds);digest=layout_fingerprint(rows);aliases[view]=canon.get(digest);canon.setdefault(digest,view);views[view]=rows
words=sorted({x['token'] for rows in views.values() for x in rows});ids={word:i for i,word in enumerate(words)};dump(O/'unique_words.json',words);baseline={m:{} for m in books};label_checks=0
with gzip.open(O/'native_baseline_graphs.jsonl.gz','wt',encoding='utf8',compresslevel=6,newline='\n') as out:
 for i,word in enumerate(words):
  for model in books:
   orig=graphs[model,'author'].parse(word);rev=graphs[model,'reversed'].parse(word);assert_label_invariant(orig,rev);label_checks+=1;baseline[model][word]=summary(orig)
   for label,z in [('author',orig),('reversed',rev)]:out.write(json.dumps(dict(word_id=i,model=model,labels=label,graph_id=f'{model}_{label}_{i}',scope='HYPOTHETICAL_LABELS_NOT_TRANSLATION',result=z),ensure_ascii=False,separators=(',',':'))+'\n')
  if (i+1)%512==0:
   out.flush();elapsed=time.perf_counter()-start;dump(O/'progress.json',dict(stage='native_baseline',words=i+1,total=len(words),seconds=elapsed));print(load(O/'progress.json'),flush=True)
   if elapsed>600:dump(O/'execution_incomplete.json',dict(stage='native_baseline',words=i+1,seconds=elapsed));sys.exit(2)
view_info={};group_info={};length_info={}
for view,rows in views.items():
 path=O/(view+'_original_row_references.jsonl.gz')
 with gzip.open(path,'wt',encoding='utf8',compresslevel=6,newline='\n') as out:
  for index,row in enumerate(rows):out.write(json.dumps(dict(source_archive=f'results/E180/v1/{view}/token_predictions.jsonl.gz',source_archive_sha256=r['inputs'][f'results/E180/v1/{view}/token_predictions.jsonl.gz'],row_index=index,input_row=row,word_id=ids[row['token']],graph_ids={m+'_'+l:f'{m}_{l}_{ids[row["token"]]}' for m in books for l in ('author','reversed')}),ensure_ascii=False,separators=(',',':'))+'\n')
 view_info[view]=dict(layout_sha256=layout_fingerprint(rows),calculation_alias=aliases[view],source_archive=f'results/E180/v1/{view}/token_predictions.jsonl.gz',occurrences=len(rows),physical_groups=len({x['folio_group'] for x in rows}),pages=len({x['page'] for x in rows}),models={m:aggregate(rows,baseline[m]) for m in books})
 bygroup=defaultdict(list);bylength=defaultdict(list)
 for row in rows:bygroup[row['folio_group']].append(row);bylength[row['length']].append(row)
 group_info[view]={g:{m:aggregate(bygroup.get(g,[]),baseline[m]) for m in books} for g in sorted(k for k,v in split.items() if v['split']=='train')};length_info[view]={str(L):{m:aggregate(bylength[L],baseline[m]) for m in books} for L in sorted(bylength)}
dump(O/'group_summary.json',group_info);dump(O/'length_summary.json',length_info);control_summaries={};control_label_checks=0
with gzip.open(O/'permuted_word_scores.jsonl.gz','wt',encoding='utf8',compresslevel=6,newline='\n') as out:
 for seed in SEEDS:
  lookups={m:{} for m in books}
  for i,word in enumerate(words):
   shuffled=permuted_word(word,seed)
   for model in books:
    orig=graphs[model,'author'].parse(shuffled);rev=graphs[model,'reversed'].parse(shuffled);assert_label_invariant(orig,rev);control_label_checks+=1;lookups[model][word]=summary(orig);out.write(json.dumps(dict(word_id=i,seed=seed,model=model,permuted_token=shuffled,unchanged=shuffled==word,codepoint_multiset_preserved=True,author_summary=summary(orig),reversed_summary=summary(rev),label_invariance_pass=True),ensure_ascii=False,separators=(',',':'))+'\n')
   if (i+1)%512==0:
    out.flush();elapsed=time.perf_counter()-start;dump(O/'progress.json',dict(stage='permutations',seed=seed,words=i+1,total=len(words),seconds=elapsed));print(load(O/'progress.json'),flush=True)
    if elapsed>600:dump(O/'execution_incomplete.json',dict(stage='permutations',seed=seed,words=i+1,seconds=elapsed));sys.exit(2)
  control_summaries[str(seed)]={view:{m:aggregate(rows,lookups[m]) for m in books} for view,rows in views.items()};out.flush();dump(O/'progress.json',dict(stage='permutations',completed_seed=seed,seconds=time.perf_counter()-start));print(load(O/'progress.json'),flush=True)
dump(O/'permutation_summaries.json',control_summaries);native_gates={m:all(view_info[v]['models'][m]['supported_tokens']==view_info[v]['occurrences'] for v in VIEWS) for m in books};order_questions={}
for view in VIEWS:
 order_questions[view]={m:dict(original_supported=view_info[view]['models'][m]['supported_tokens'],sum19_permuted_supported=sum(control_summaries[str(seed)][view][m]['supported_tokens'] for seed in SEEDS),permutations=19,original_exceeds_mean=view_info[view]['models'][m]['supported_tokens']*19>sum(control_summaries[str(seed)][view][m]['supported_tokens'] for seed in SEEDS),descriptive_not_pvalue=True) for m in books}
summary_record=dict(views=view_info,unique_literal_words=len(words),distinct_layout_calculations=len(canon),source_control_cases=2668,native_baseline_graphs=4*len(words),native_label_invariance_comparisons=label_checks,permuted_word_model_cases=19*2*len(words),permuted_label_invariance_comparisons=control_label_checks,strict_exact_codebook_gates=native_gates,order_questions=order_questions,all_order_questions_pass=all(z['original_exceeds_mean'] for m in order_questions.values() for z in m.values()),source_labels_not_native_translation=True,unrestricted_codebook_overapproximation=True,TRAIN_archive_only=True,CAL_FINAL_global_native_parser_used=False)
dump(O/'summary.json',summary_record);dump(O/'actual_exposure.json',dict(scope='six prior sealed E180 TRAINtoken archives only',all_original_rows_retained=True,physical_groups=sorted({x['folio_group'] for rows in views.values() for x in rows}),original_roles_unchanged=True,CAL_FINAL_native_global_parse=False));dump(O/'execution.json',dict(seconds=time.perf_counter()-start,fixtures=37,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(dict(status='complete',native_gates=native_gates,order_all=summary_record['all_order_questions_pass'],unique_words=len(words),seconds=time.perf_counter()-start))
