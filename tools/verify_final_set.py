"""E075 exhaustive independent subset and literal-word verification."""
import sys,json,gzip,itertools,io,unittest,math
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E075/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E075_preregistration.json');st=load(out/'started.json');fr=load(out/'enumeration_frozen.json');es=load(out/'evaluation_started.json')
for p,h in {**reg['input_hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256'],'tools/run_final_set.py':st['runner_sha256'],'src/statistics/final_set.py':st['module_sha256']}.items():assert sha(p)==h
assert reg['frozen_utc']<st['created_utc']<fr['frozen_utc']<es['created_utc'] and fr['candidate_sha256']==sha(out/'candidate_sets.json') and es['frozen_sha256']==sha(out/'enumeration_frozen.json');candidates=load(out/'candidate_sets.json');expected_assessments=[];summaries=[];combinations=0;literal_checks=0;he_rows=None
for r in candidates:
 v=r['view'];req=load(f'results/E071/v1/request_{v}.json');k=len(req['alphabet']);rows=dict(estimation=readgz(f'results/E071/v1/estimation_{v}.jsonl.gz'),evaluation1=readgz(f'results/E071/v1/evaluation_{v}.jsonl.gz'),evaluation2=readgz(f'results/E072/v1/evaluation_{v}.jsonl.gz'));raw={s:[[ord(c)-0xE000 for c in w['ciphertext']] for w in rr] for s,rr in rows.items()};obs=set(i for w in raw['estimation'] for i in w);repeated=set(i for w in raw['estimation'] for i,n in Counter(w).items() if n>1);frequency=Counter(i for w in raw['estimation'] for i in w);eligible=sorted(obs-repeated);edges=[set() for _ in range(k)]
 for word in raw['estimation']:
  for i in set(word):edges[i].update(j for j in set(word) if j!=i)
 expected=dict(alphabet_size=k,observed=sorted(obs),repeated=sorted(repeated),eligible=eligible,edges=[sorted(e) for e in edges],frequency=[frequency[i] for i in range(k)]);assert r['graph']==expected
 sets=[]
 # Full combination enumeration over eligible symbols; direct independent pair co-occurrence criterion.
 forbidden={frozenset((i,j)) for w in raw['estimation'] for i,j in itertools.combinations(sorted(set(w)),2)}
 for subset in itertools.combinations(eligible,5):
  combinations+=1
  if not any(frozenset(pair) in forbidden for pair in itertools.combinations(subset,2)):sets.append(list(subset))
 assert sets==r['sets'];evalrows=[]
 def evaluate(subset):
  global literal_checks
  outrow={}
  for stage,ww in raw.items():
   bad=[w for w in ww if sum(w.count(i) for i in subset)>1];literal_checks+=len(ww);observed=set(i for w in ww for i in w);outrow[stage]=dict(occurrences=len(ww),bag_types=len({tuple(sorted(w)) for w in ww}),violating_occurrences=len(bad),violating_bag_types=len({tuple(sorted(w)) for w in bad}),missing_members=sorted(set(subset)-observed))
  return outrow
 for subset in sets:evalrows.append(dict(view=v,subset=subset,stages=evaluate(subset)))
 expected_assessments+=evalrows;summaries.append(dict(view=v,eligible=len(eligible),feasible_sets=len(sets),survives_evaluation1=sum(x['stages']['evaluation1']['violating_occurrences']==0 for x in evalrows),survives_evaluation2=sum(x['stages']['evaluation2']['violating_occurrences']==0 for x in evalrows),survives_both=sum(x['stages']['evaluation1']['violating_occurrences']==0 and x['stages']['evaluation2']['violating_occurrences']==0 for x in evalrows)))
 if v=='HE_FINAL':he_rows=rows;he_sets=sets;he_raw=raw
 print(dict(view=v,verified=True),flush=True)
assert expected_assessments==load(out/'candidate_evaluation.json');finals=set('ךםןףץ');truth=next(r for r in load('results/E071/v1/evaluation_keys.json') if r['view']=='HE_FINAL');a=truth['alphabet'];true_set=[i for i,x in enumerate(truth['cipher_to_plain_indices']) if a[x] in finals];expected_keys=[dict(source='truth',start=None,selected=False,subset=true_set)]
for e in ['E071','E072']:
 selected=next(r for r in load(f'results/{e}/v1/selected_keys.json')['rows'] if r['view']=='HE_FINAL')['start']
 for start in range(4):
  key=json.loads(gzip.decompress((ROOT/f'results/{e}/v1/search_HE_FINAL_{start}.json.gz').read_bytes()))['final_key'];expected_keys.append(dict(source=e,start=start,selected=start==selected,subset=[i for i,x in enumerate(key) if a[x] in finals]))
for r in expected_keys:
 stages={}
 for stage,ww in he_raw.items():
  bad=[w for w in ww if sum(i in r['subset'] for i in w)>1];stages[stage]=dict(occurrences=len(ww),bag_types=len({tuple(sorted(w)) for w in ww}),violating_occurrences=len(bad),violating_bag_types=len({tuple(sorted(w)) for w in bad}),missing_members=sorted(set(r['subset'])-{i for w in ww for i in w}));literal_checks+=len(ww)
 r.update(exact_final_set=r['subset']==true_set,estimation_feasible=r['subset'] in he_sets,stages=stages)
assert expected_keys==load(out/'hebrew_key_sets.json');positions=[];exceptions=[]
for stage,rr in he_rows.items():
 words=occ=cb=pb=0
 for r in rr:
  indices=[i for i,ch in enumerate(r['target']) if ch in finals];badcount=len(indices)>1;badpos=any(i<len(r['target'])-1 for i in indices);words+=bool(indices);occ+=len(indices);cb+=badcount;pb+=badpos
  if badcount or badpos:exceptions.append(dict(stage=stage,token_id=r['token_id'],target=r['target'],positions=indices,count_violation=badcount,position_violation=badpos))
 positions.append(dict(stage=stage,n=len(rr),words_with_final=words,final_occurrences=occ,count_violations=cb,nonterminal_words=pb))
assert dict(summary=positions,exceptions=exceptions)==load(out/'source_position_audit.json');assert load(out/'summary.json')==dict(views=summaries,true_final_set=true_set,hebrew_true_set_feasible=true_set in he_sets,source_exceptions=len(exceptions))
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_final_set');stream=io.StringIO();t=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue());assert t.wasSuccessful();dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_final_set.py'),tests=t.testsRun,prior_unique_hash_checks=len(prior),eligible_combinations=combinations,candidate_sets=len(expected_assessments),candidate_stage_assessments=len(expected_assessments)*3,literal_word_checks=literal_checks,hebrew_key_sets=len(expected_keys),source_words=sum(len(x) for x in he_rows.values()),main_holdout_used=False));print(load(out/'validation.json'),flush=True)
