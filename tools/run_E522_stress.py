from pathlib import Path
import sys,json,subprocess,time,hashlib,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.segment_character_prior import fit,Prior
p=load('data/metadata/E522_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E522/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_segment_character_prior'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 9 tests' in q.stderr
external=load('results/E520/v1/external_scoring_segments.json');model=fit([r['scoring_text'] for r in external],p['max_order'],p['alpha'],p['tau']);dump(o/'frozen_fitted_model.json',model);prior=Prior(model);source=load('results/E498/v1/case_0.json');inp=source['input'];spans=load('results/E520/v1/legacy_scoring_segments.json');truth=inp['actual_observed_key'];vocab=set(inp['vocabulary']);swaps=load('results/E500/v1/admissible_countermodels.json');assert len(swaps)==1
keys=[(f'INFERRED_{i:02d}',k,'CENSORED_SEARCH_RETURNED') for i,k in enumerate(source['result']['solutions'])]+[('ORACLE_TRUTH',truth,'ORACLE_SUPPLIED_KNOWN_KEY'),('ORACLE_COUNTERMODEL',swaps[0]['full_key'],'ORACLE_INFORMED_SWAP')];assert len(keys)==82;rows=[]
for identity,key,provenance in keys:
 d=dict(key);assert len(d)==219 and len(set(d.values()))==219 and set(d)==set(dict(truth));words=[''.join(d[u] for u in w) for w in inp['encoded']];assert len(words)==718 and all(w in vocab for w in words)
 segments=[dict(line_index=s['line_index'],source_word_indices=s['source_word_indices'],words=[words[i] for i in s['source_word_indices']],text=' '.join(words[i] for i in s['source_word_indices'])) for s in spans]
 rows.append(dict(identity=identity,provenance=provenance,key=key,full_decoded_words=words,scoring_segments=segments,actual_key=key==truth,exact_word_occurrences=sum(a==b for a,b in zip(words,inp['actual_plaintext'])),key_CP_cost=sum(map(len,d.values()))))
oracle=next(r for r in rows if r['identity']=='ORACLE_TRUTH');assert oracle['full_decoded_words']==inp['actual_plaintext']
for seed in list(range(10))+['REVERSE']:
 segments=[]
 for s in oracle['scoring_segments']:
  if seed=='REVERSE':permutation=list(reversed(range(len(s['words']))))
  else:permutation=sorted(range(len(s['words'])),key=lambda i:(hashlib.sha256(f"E522_SHUFFLE_V1\0{seed}\0{s['line_index']}\0{i}".encode('utf8')).hexdigest(),i))
  words=[s['words'][i] for i in permutation];segments.append(dict(line_index=s['line_index'],source_word_indices=s['source_word_indices'],permutation=permutation,words=words,text=' '.join(words)))
 rows.append(dict(identity='ORDER_CONTROL_'+str(seed),provenance='ORACLE_WORD_ORDER_CONTROL',scoring_segments=segments,actual_key=False,key=None,full_decoded_words=None,key_CP_cost=None))
assert len(rows)==93;dump(o/'candidate_and_order_control_inputs.json',rows);scores=[]
for ci,row in enumerate(rows):
 assert time.monotonic()-start<p['maximum_seconds']
 for order in p['orders']:
  segment_scores=[dict(line_index=s['line_index'],result=prior.score(s['text'],order)) for s in row['scoring_segments']];total=math.fsum(s['result']['log_probability'] for s in segment_scores);events=sum(s['result']['events'] for s in segment_scores)
  scores.append(dict(identity=row['identity'],order=order,segment_scores=segment_scores,total_log_probability=total,total_events=events,mean_log_probability=total/events,unknown_occurrences=sum(s['result']['unknown_occurrences'] for s in segment_scores),length_preference=-events,key_CP_cost=row['key_CP_cost']))
 dump(o/'candidate_progress.json',dict(completed_identities=ci+1,body_seconds=time.monotonic()-start))
dump(o/'all_scores.json',scores);by={(r['identity'],r['order']):r for r in scores};ranking=[];missing=[]
for order in p['orders']:
 correct=by['ORACLE_TRUTH',order]
 for field in ['total_log_probability','mean_log_probability']:
  candidates=[by[r['identity'],order] for r in rows[:82]];wrong=[r for r in candidates if r['identity']!='ORACLE_TRUTH'];best=max(r[field] for r in wrong);value=correct[field];ranking.append(dict(order=order,field=field,oracle_rank_min=1+sum(r[field]>value+p['tie_tolerance'] for r in wrong),oracle_tied_identities=sum(abs(r[field]-value)<=p['tie_tolerance'] for r in candidates),oracle_minus_best_wrong=value-best,best_wrong_identities=[r['identity'] for r in wrong if abs(r[field]-best)<=p['tie_tolerance']],oracle_strictly_best=value>best+p['tie_tolerance']))
  for name,subset in [('INFERRED_ONLY_80',candidates[:80]),('ALL_EXCEPT_ORACLE_TRUTH',[r for r in candidates if r['identity']!='ORACLE_TRUTH'])]:
   top=max(r[field] for r in subset);winners=[r['identity'] for r in subset if abs(r[field]-top)<=p['tie_tolerance']];missing.append(dict(order=order,field=field,subset=name,candidates=len(subset),raw_best_identities=winners,correct_key_present=False,all_selected_keys_wrong=True,calibrated_abstention='UNAVAILABLE'))
permutations=[]
for row in rows[82:]:
 for order in p['orders']:
  value=by[row['identity'],order];correct=by['ORACLE_TRUTH',order];assert value['total_events']==correct['total_events'];delta=correct['total_log_probability']-value['total_log_probability']
  if order==0:assert abs(delta)<1e-8
  permutations.append(dict(identity=row['identity'],order=order,original_minus_permuted_total=delta,original_strictly_better=delta>p['tie_tolerance']))
dump(o/'rankings.json',ranking);dump(o/'missing_answer_controls.json',missing);dump(o/'word_order_controls.json',permutations)
projected={tuple(s['text'] for s in r['scoring_segments']) for r in rows[:82]};summary=dict(status='pass_execution',training_segments=517,training_CP=model['training_codepoints'],alphabet_CP=len(model['alphabet']),candidate_identities=82,distinct_projected_readings=len(projected),word_order_controls=11,score_rows=len(scores),P1='SUPPORTED' if all(r['oracle_strictly_best'] for r in ranking if r['order']==5) else 'FAIL_ORACLE_NOT_STRICTLY_BEST_BOTH_SCORES',P3='PASS_UNIGRAM_PERMUTATION_INVARIANCE',rankings=ranking,body_seconds=time.monotonic()-start,parity='UNESTABLISHED',no_native_or_protected_values=True,oracle_not_inferred=True);dump(o/'summary.json',summary);print({k:v for k,v in summary.items() if k!='rankings'},flush=True)
