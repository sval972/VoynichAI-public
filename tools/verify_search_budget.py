"""E072 independent IDs, bag-search replay and prediction audit."""
import sys,json,gzip,random,io,unittest,time
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from tools.replay_bag_search_v2 import replay
out=ROOT/'results/E072/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E072_preregistration.json');m=load(out/'manifest.json');f=load(out/'selected_keys.json');es=load(out/'evaluation_started.json');assert m['status']=='search_complete' and reg['frozen_utc']<m['created_utc']<f['frozen_utc']<es['created_utc'];assert sha(out/'selected_keys.json')==es['freeze_sha256'] and es['evaluator_sha256']==sha('tools/evaluate_search_budget.py') and es['module_sha256']==sha('src/statistics/separate_passage.py')
for p,h in {**reg['input_hashes'],**m['hashes'],**m['requests'],**m['truth_files'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256']}.items():assert sha(p)==h,p
assert len(m['processes'])==16
for p in m['processes']:assert p['exit_code']==0 and p['output_sha256']==sha(p['output'])
original=(ROOT/'src/models/bag_key_search.py').read_text(encoding='utf-8');adapted=(ROOT/'src/models/bag_key_search_v2.py').read_text(encoding='utf-8');oldline="assert r['settings']==dict(steps=5000,start_count=4,temperature_start=20.0,temperature_end=0.2,greedy_steps=25)";newline="assert r['settings'].get('steps') in (5000,50000) and r['settings']==dict(steps=r['settings']['steps'],start_count=4,temperature_start=20.0,temperature_end=0.2,greedy_steps=25)";assert adapted.replace(newline,oldline)==original
assert (ROOT/'tools/key_search_worker_v2.py').read_text().replace('from src.models.bag_key_search_v2 import','from src.models.bag_key_search import')==(ROOT/'tools/key_search_worker.py').read_text()
VIEWS=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];LANGS=['Arabic','English','Hebrew','Latin'];old=defaultdict(set);fit=defaultdict(dict)
for path in ['results/E055/v1/selected_blocks.jsonl.gz','results/E057/v1/selected_blocks.jsonl.gz']:
 for row in readgz(path):
  for b in row['blocks']:old[row['view']].update(b['token_ids'])
for v in VIEWS:old[v].update(r['token_id'] for r in readgz(f'results/E071/v1/evaluation_{v}.jsonl.gz'))
for r in readgz('results/E063/v1/lexicons.jsonl.gz'):
 for c in r['candidates']:fit[r['view']][c['word']]=c['fit_count']
keys={r['view']:r for r in load(out/'evaluation_keys.json')};totals=Counter();predictions=[];summaries=[];blocks=[];ids_checked=0
for vi,(v,lang) in enumerate(zip(VIEWS,LANGS)):
 req=load(out/f'request_{v}.json');a=sorted(set(''.join(fit[v])));k=len(a);truth=list(range(k));random.Random(71000+vi).shuffle(truth);assert keys[v]==dict(view=v,alphabet=a,cipher_to_plain_indices=truth);inverse={a[j]:chr(0xE000+i) for i,j in enumerate(truth)};stage_rows={}
 for stage,book_specs in [('estimation',[('LEV',7000)]),('evaluation',[('NUM',6000),('DEU',6000)])]:
  rows=[]
  for book,end in book_specs:
   tokens=[(r['verse_id'],t) for r in readgz(f'results/E055/v1/{lang}_{book}_tokens.jsonl.gz') for t in r['tokens'] if t['eligible'] and t['outputs'][v]];assert len(tokens)>=end
   for pos in range(4000 if stage=='estimation' else 5000,end):
    verse,t=tokens[pos];assert t['token_id'] not in old[v];target=t['outputs'][v];assert set(target)<=set(a);rows.append(dict(token_id=t['token_id'],target=target,verse_id=verse,position=pos,view=v,book=book,block=pos//500,ciphertext=''.join(inverse[c] for c in target)))
  assert rows==readgz(out/f'{stage}_{v}.jsonl.gz');stage_rows[stage]=rows;ids_checked+=len(rows)
 assert not {r['token_id'] for r in stage_rows['estimation']} & {r['token_id'] for r in stage_rows['evaluation']}
 bags=Counter(tuple(sorted(Counter(ord(c)-0xE000 for c in r['ciphertext']).items())) for r in stage_rows['estimation']);expected=dict(view=v,view_index=vi,alphabet=a,fit_words=[dict(word=w,count=n) for w,n in sorted(fit[v].items())],cipher_bags=[dict(counts=[list(p) for p in b],weight=n) for b,n in sorted(bags.items())],base=max(max(map(len,fit[v])),max(len(r['target']) for r in stage_rows['estimation']))+1,settings=dict(steps=50000,start_count=4,temperature_start=20.0,temperature_end=0.2,greedy_steps=25));assert req==expected
 results=[json.loads(gzip.decompress((out/f'search_{v}_{s}.json.gz').read_bytes())) for s in range(4)];totals.update(replay(req,results));best=min(range(4),key=lambda s:(-results[s]['final_score'],s));selected=next(r for r in f['rows'] if r['view']==v);assert selected['start']==best and selected['key']==results[best]['final_key'] and selected['estimation_hits']==results[best]['final_score'] and sha(selected['output'])==selected['sha256']
 lex=defaultdict(list)
 for w in fit[v]:lex[''.join(sorted(w))].append(w)
 for bag in lex:lex[bag].sort(key=lambda w:(-fit[v][w],w))
 old_selected=next(r for r in load('results/E071/v1/selected_keys.json')['rows'] if r['view']==v)
 old_result=json.loads(gzip.decompress((ROOT/f"results/E071/v1/search_{v}_{old_selected['start']}.json.gz").read_bytes()))
 for budget,start,result in [(50000,s,r) for s,r in enumerate(results)]+[(5000,old_selected['start'],old_result)]:
  key=result['final_key'];right=[x==y for x,y in zip(key,truth)]
  for stage,rows in stage_rows.items():
   local=[]
   for r in rows:
    bag=''.join(sorted(a[key[ord(c)-0xE000]] for c in r['ciphertext']));cs=lex.get(bag,[]);truecs=lex.get(''.join(sorted(r['target'])),[]);pred=cs[0] if cs else '<UNK>';tp=truecs[0] if truecs else '<UNK>';local.append(dict(token_id=r['token_id'],book=r['book'],block=r['block'],bag_hit=bool(cs),prediction=pred,correct=pred==r['target'],correct_key_hit=bool(truecs),correct_key_prediction=tp,correct_key_correct=bool(truecs) and tp==r['target'],oracle_target_present=r['target'] in truecs))
   def counts(rr):return dict(n=len(rr),**{field:sum(r[field] for r in rr) for field in ['bag_hit','correct','correct_key_hit','correct_key_correct','oracle_target_present']})
   cc=Counter(ord(c)-0xE000 for r in rows for c in r['ciphertext']);acc=dict(alphabet_size=k,correct_symbols=sum(right),observed_symbols=len(cc),correct_observed_symbols=sum(right[i] for i in cc),characters=sum(cc.values()),correct_characters=sum(n*right[i] for i,n in cc.items()),unobserved_symbols=[i for i in range(k) if i not in cc],exact_key=all(right));summaries.append(dict(view=v,start=start,selected=(start==best if budget==50000 else True),budget=budget,stage=stage,counts=counts(local),key_accuracy=acc));predictions += [dict(r,view=v,start=start,stage=stage,budget=budget) for r in local]
   for book,block in sorted(set((r['book'],r['block']) for r in local)):blocks.append(dict(view=v,start=start,stage=stage,budget=budget,book=book,block=block,counts=counts([r for r in local if r['book']==book and r['block']==block])))
   if stage=='estimation':assert counts(local)['bag_hit']==result['final_score']
 print(dict(view=v,verified=True),flush=True)
assert predictions==readgz(out/'predictions.jsonl.gz') and summaries==load(out/'evaluation.json') and blocks==load(out/'block_evaluation.json')
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(x) for x in ['tests.test_separate_passage','tests.test_bag_key_search','tests.test_search_budget']]);stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue());assert test.wasSuccessful()
dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_search_budget.py'),replay_sha256=sha('tools/replay_bag_search_v2.py'),tests=test.testsRun,prior_unique_hash_checks=len(prior),token_ids=ids_checked,prediction_rows=len(predictions),block_rows=len(blocks),search_starts=16,replay=dict(totals),selected_exact_keys=sum(r['selected'] and r['budget']==50000 and r['stage']=='evaluation' and r['key_accuracy']['exact_key'] for r in summaries),main_holdout_used=False));print(load(out/'validation.json'),flush=True)
