"""E065 independent translated-string scoring and whole-key aggregation."""
import sys,io,unittest,itertools
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E065/v1';assert not (out/'validation.json').exists();reg=load('data/metadata/E065_preregistration.json');start=load('results/E065/v1/started.json');prior=prior_checks();assert start['created_utc']>reg['frozen_utc']
for p,h in {**reg['input_hashes'],**start['hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256']}.items():assert sha(p)==h
lex=defaultdict(dict);words=defaultdict(dict)
for r in readgz('results/E063/v1/lexicons.jsonl.gz'):
 for c in r['candidates']:words[r['view']][c['word']]=c['fit_count']
for v,counts in words.items():
 for w in counts:lex[v].setdefault(''.join(sorted(w)),[]).append(w)
 for key in lex[v]:lex[v][key].sort(key=lambda w:(-counts[w],w))
query=readgz('results/E063/v1/occurrences.jsonl.gz');blocks=defaultdict(list)
for r in query:blocks[tuple(r[k] for k in ('view','batch','book','block'))].append(r)
inventories={};pairs={};reference_swaps={};type_checks=0
for v,counts in sorted(words.items()):
 alphabet=sorted(set(''.join(counts)));pairs[v]=list(itertools.combinations(alphabet,2));ww=[r['target'] for r in query if r['view']==v];extra=Counter(ch for w in ww for ch in w if ch not in alphabet);inventories[v]=dict(alphabet=alphabet,pairs=[list(p) for p in pairs[v]],query_only_characters=dict(sorted(extra.items())),query_only_character_occurrences=sum(extra.values()),query_words_with_nonfit_characters=sum(bool(set(w)-set(alphabet)) for w in ww))
 for pair in pairs[v]:
  a,b=pair;table=str.maketrans({a:b,b:a});assert all(ch.translate(table).translate(table)==ch for ch in alphabet);type_values={}
  for w in set(ww):
   changed=w.translate(table);key=''.join(sorted(changed));old=''.join(sorted(w));candidates=lex[v].get(key,[]);prediction=candidates[0] if candidates else '<UNK>';type_values[w]=(int(bool(candidates)),int(prediction==w),int(key!=old));type_checks+=1
   assert sorted(Counter(w).values())==sorted(Counter(changed).values())
   if key!=old:assert prediction!=w
  for key,rows in blocks.items():
   if key[0]!=v:continue
   wc=Counter(r['target'] for r in rows);sums=[sum(n*type_values[w][i] for w,n in wc.items()) for i in range(3)];reference_swaps[(key,pair)]=dict(n=len(rows),hits=sums[0],correct=sums[1],changed_bags=sums[2])
assert inventories==load('results/E065/v1/inventories.json')
identities=[]
prior_predictions={r['id']:r for r in readgz('results/E064/v1/predictions.jsonl.gz')}
for key,rows in sorted(blocks.items()):
 hits=correct=0
 for r in rows:
  candidates=lex[key[0]].get(''.join(sorted(r['target'])),[]);prediction=candidates[0] if candidates else '<UNK>';hits+=bool(candidates);correct+=prediction==r['target'];assert prediction==prior_predictions[r['id']]['unigram']
 identities.append(dict(**dict(zip(('view','batch','book','block'),key)),n=len(rows),hits=hits,correct=correct,changed_bags=0))
assert identities==load('results/E065/v1/block_identity.json')
swaps=readgz('results/E065/v1/block_swaps.jsonl.gz');seen=set()
for row in swaps:
 key=tuple(row[k] for k in ('view','batch','book','block'));pair=tuple(row['pair']);assert (key,pair) not in seen;seen.add((key,pair));assert {k:row[k] for k in ('n','hits','correct','changed_bags')}==reference_swaps[(key,pair)]
assert seen==set(reference_swaps)
summary=[];aggregates=[]
for fields in [('view','batch','book','block'),('view','batch','book'),('view','batch'),('view',)]:
 base_groups=defaultdict(list)
 for r in identities:base_groups[tuple(r[k] for k in fields)].append(r)
 for key,base_rows in sorted(base_groups.items()):
  meta=dict(level='|'.join(fields),**dict(zip(fields,key)));base={k:sum(r[k] for r in base_rows) for k in ('n','hits','correct','changed_bags')};same_keys=[tuple(r[k] for k in ('view','batch','book','block')) for r in base_rows];rr=[]
  for pair in pairs[key[0]]:
   score={k:sum(reference_swaps[(bk,pair)][k] for bk in same_keys) for k in ('n','hits','correct','changed_bags')};rr.append(dict(pair=list(pair),**score))
  cmp=dict(better=0,tied_changed=0,invisible=0,worse=0)
  for r in rr:
   assert r['correct']<=base['correct']
   if not r['changed_bags']:assert r['correct']==base['correct'] and r['hits']==base['hits'];cmp['invisible']+=1
   elif r['hits']==base['hits']:cmp['tied_changed']+=1
   elif r['hits']>base['hits']:cmp['better']+=1
   else:cmp['worse']+=1
  maximum=max([base['hits']]+[r['hits'] for r in rr]);best=[r for r in rr if r['hits']==maximum];recoveries=[r['correct'] for r in best]+([base['correct']] if base['hits']==maximum else []);summary.append(dict(**meta,n=base['n'],identity_hits=base['hits'],identity_correct=base['correct'],swap_count=len(rr),comparison=cmp,max_hits=maximum,identity_maximizer=base['hits']==maximum,best_swaps=[r['pair'] for r in best],maximizer_recovery_min=min(recoveries),maximizer_recovery_max=max(recoveries)))
  if len(fields)<4:aggregates.extend(dict(**meta,**r) for r in rr)
assert summary==load('results/E065/v1/summaries.json') and aggregates==readgz('results/E065/v1/aggregate_swaps.jsonl.gz')
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_key_swap');stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue(),encoding='utf-8');assert result.wasSuccessful()
run=load('results/E065/v1/run.json');assert run['block_key_rows']==len(swaps) and run['pairs']==sum(map(len,pairs.values())) and run['aggregate_key_rows']==len(aggregates)
dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_key_swap.py'),tests=result.testsRun,prior_unique_hash_checks=len(prior),translated_type_checks=type_checks,block_key_rows=len(swaps),aggregate_key_rows=len(aggregates),summary_rows=len(summary),identity_prediction_checks=len(query),main_holdout_used=False));print(load('results/E065/v1/validation.json'))
