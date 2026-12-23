"""Independent E066 string-bag replay, encryption audit and truth-only evaluation."""
import sys,json,gzip,itertools,random,math,io,unittest,time
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E066/v1';assert not (out/'validation.json').exists();reg=load('data/metadata/E066_preregistration.json');manifest=load(out/'manifest.json');prior=prior_checks();assert manifest['status']=='search_complete' and manifest['created_utc']>reg['frozen_utc']
for p,h in {**reg['input_hashes'],**manifest['hashes'],**manifest['requests'],**manifest['truth_files'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256']}.items():assert sha(p)==h
for process in manifest['processes']:assert process['exit_code']==0 and sha(process['output'])==process['output_sha256']
assert len(manifest['processes'])==16
# Static worker boundary: the sole scientific module contains no file/network access.
module=(ROOT/'src/models/bag_key_search.py').read_text(encoding='utf-8');assert all(x not in module for x in ('evaluation_', 'read_text(', 'open(', '66000'))
fit=defaultdict(dict)
for row in readgz('results/E063/v1/lexicons.jsonl.gz'):
 for c in row['candidates']:fit[row['view']][c['word']]=c['fit_count']
source=readgz('results/E063/v1/occurrences.jsonl.gz');keys={r['view']:r for r in load(out/'evaluation_keys.json')};summaries=[];predictions=[];block_rows=[];proposal_checks=greedy_checks=accepted_checks=0;type_checks=0
for vi,v in enumerate(['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']):
 request=load(out/('request_'+v+'.json'));assert set(request)=={'view','view_index','alphabet','fit_words','cipher_bags','base','settings'};alphabet=sorted(set(''.join(fit[v])));k=len(alphabet);truth=list(range(k));random.Random(66000+vi).shuffle(truth);assert keys[v]==dict(view=v,cipher_symbols=[chr(0xE000+i) for i in range(k)],cipher_to_plain_indices=truth,alphabet=alphabet)
 inverse={alphabet[p]:chr(0xE000+c) for c,p in enumerate(truth)};selected=[r for r in source if r['view']==v];evaluation=readgz(out/('evaluation_'+v+'.jsonl.gz'));bag_counts=Counter()
 for r,e in zip(selected,evaluation):
  cipher=''.join(inverse[ch] for ch in r['target']);expected=dict(id=r['id'],ciphertext=cipher,target=r['target'],view=v,batch=r['batch'],book=r['book'],block=r['block'],token_id=r['token_id']);assert e==expected;bag_counts[tuple(sorted(Counter(ord(ch)-0xE000 for ch in cipher).items()))]+=1
 assert len(selected)==len(evaluation)==12000
 expected_request=dict(view=v,view_index=vi,alphabet=alphabet,fit_words=[dict(word=w,count=n) for w,n in sorted(fit[v].items())],cipher_bags=[dict(counts=[list(x) for x in bag],weight=n) for bag,n in sorted(bag_counts.items())],base=max(max(map(len,fit[v])),max(len(r['target']) for r in selected))+1,settings=dict(steps=5000,start_count=4,temperature_start=20.0,temperature_end=0.2,greedy_steps=25));assert request==expected_request
 lex=defaultdict(list)
 for w in fit[v]:lex[''.join(sorted(w))].append(w)
 for bag in lex:lex[bag].sort(key=lambda w:(-fit[v][w],w))
 bags=[r['counts'] for r in request['cipher_bags']];weights=[r['weight'] for r in request['cipher_bags']];pairs=list(itertools.combinations(range(k),2));columns=[[dict(bag).get(i,0) for bag in bags] for i in range(k)];affected={p:[i for i,(a,b) in enumerate(zip(columns[p[0]],columns[p[1]])) if a!=b] for p in pairs};cc=Counter();pc=Counter()
 for bag,n in zip(bags,weights):
  for i,count in bag:cc[i]+=count*n
 for w,n in fit[v].items():
  for ch in w:pc[alphabet.index(ch)]+=n
 def strings(key):return [''.join(sorted(''.join(alphabet[key[i]]*n for i,n in bag))) for bag in bags]
 def direct_trial(key,current,pair):
  a,b=pair;table=str.maketrans({alphabet[key[a]]:alphabet[key[b]],alphabet[key[b]]:alphabet[key[a]]});changes=[];delta=0
  for i in affected[pair]:
   new=''.join(sorted(current[i].translate(table)));delta+=weights[i]*(int(new in lex)-int(current[i] in lex));changes.append((i,new))
  return delta,changes
 for start in range(4):
  t=time.perf_counter();result=json.loads(gzip.decompress((out/f'search_{v}_{start}.json.gz').read_bytes()));assert result['view']==v and result['start']==start;key=list(range(k))
  if start:random.Random(67000+10*vi+start).shuffle(key)
  else:
   for a,b in zip(sorted(range(k),key=lambda i:(-cc[i],i)),sorted(range(k),key=lambda i:(-pc[i],i))):key[a]=b
  assert key==result['initial_key'];current=strings(key);score=sum(n*(s in lex) for s,n in zip(current,weights));assert score==result['initial_score'];best_score=score;best_key=list(key);rng=random.Random(68000+10*vi+start);assert len(result['annealing'])==5000
  for step,event in enumerate(result['annealing']):
   pair=tuple(sorted(rng.sample(range(k),2)));delta,changes=direct_trial(key,current,pair);temperature=20*(0.2/20)**(step/4999);u=rng.random() if delta<0 else None;accepted=delta>=0 or u<math.exp(delta/temperature)
   if accepted:
    a,b=pair;key[a],key[b]=key[b],key[a];score+=delta
    for i,s in changes:current[i]=s
    accepted_checks+=1
    if score>best_score:best_score=score;best_key=list(key)
   assert event==dict(step=step,pair=list(pair),delta=delta,uniform=u,accepted=accepted,score=score,best_score=best_score);proposal_checks+=1
  assert result['annealing_best_key']==best_key and result['annealing_best_score']==best_score;key=list(best_key);current=strings(key);score=best_score;assert 1<=len(result['greedy'])<=25
  for step,event in enumerate(result['greedy']):
   deltas=[direct_trial(key,current,p)[0] for p in pairs];greedy_checks+=len(pairs);maximum=max(deltas);pair=pairs[deltas.index(maximum)] if maximum>0 else None
   if pair:
    delta,changes=direct_trial(key,current,pair);a,b=pair;key[a],key[b]=key[b],key[a];score+=delta
    for i,s in changes:current[i]=s
    accepted_checks+=1
   assert event==dict(step=step,deltas=deltas,selected=list(pair) if pair else None,score=score)
   if pair is None:assert step==len(result['greedy'])-1
  assert result['final_key']==key and result['final_score']==score and result['greedy_local_optimum']==(result['greedy'][-1]['selected'] is None);assert current==strings(key);type_checks+=len(current)
  hits=correct=ref_hits=ref_correct=0;block=defaultdict(list)
  for r in evaluation:
   word=''.join(alphabet[key[ord(ch)-0xE000]] for ch in r['ciphertext']);candidates=lex.get(''.join(sorted(word)),[]);prediction=candidates[0] if candidates else '<UNK>';hit=bool(candidates);success=prediction==r['target'];hits+=hit;correct+=success;true_candidates=lex.get(''.join(sorted(r['target'])),[]);ref_hits+=bool(true_candidates);ref_correct+=bool(true_candidates) and true_candidates[0]==r['target'];rec=dict(id=r['id'],view=v,start=start,batch=r['batch'],book=r['book'],block=r['block'],prediction=prediction,target=r['target'],bag_hit=hit,correct=success);predictions.append(rec);block[(r['batch'],r['book'],r['block'])].append(rec)
  right=[key[i]==truth[i] for i in range(k)];summaries.append(dict(view=v,start=start,initial_hits=result['initial_score'],final_hits=hits,correct_key_hits=ref_hits,word_correct=correct,correct_key_word_correct=ref_correct,n=len(evaluation),alphabet_size=k,correct_symbols=sum(right),observed_symbols=len(cc),correct_observed_symbols=sum(right[i] for i in cc),cipher_character_occurrences=sum(cc.values()),correct_character_occurrences=sum(n*right[i] for i,n in cc.items()),wrong_symbols=[dict(cipher_index=i,predicted=alphabet[key[i]],truth=alphabet[truth[i]]) for i in range(k) if not right[i]],exact_key=all(right),greedy_local_optimum=result['greedy_local_optimum']));assert hits==score
  for bk,rr in sorted(block.items()):block_rows.append(dict(view=v,start=start,batch=bk[0],book=bk[1],block=bk[2],n=len(rr),hits=sum(r['bag_hit'] for r in rr),correct=sum(r['correct'] for r in rr)))
  print(dict(view=v,start=start,verified_seconds=round(time.perf_counter()-t,2)),flush=True)
assert summaries==load(out/'evaluation.json') and predictions==readgz(out/'predictions.jsonl.gz') and block_rows==load(out/'block_evaluation.json')
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_bag_key_search');stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue(),encoding='utf-8');assert result.wasSuccessful()
dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_unknown_key_control.py'),evaluator_sha256=sha('tools/evaluate_unknown_key_control.py'),tests=result.testsRun,prior_unique_hash_checks=len(prior),annealing_proposals=proposal_checks,greedy_neighbor_scores=greedy_checks,accepted_states=accepted_checks,final_bag_type_checks=type_checks,prediction_rows=len(predictions),block_rows=len(block_rows),search_starts=len(summaries),exact_keys=sum(r['exact_key'] for r in summaries),main_holdout_used=False));print(load(out/'validation.json'),flush=True)
