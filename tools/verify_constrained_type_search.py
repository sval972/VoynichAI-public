"""E076 final independent selection, source, count-vector prediction and replay audit."""
import sys,json,gzip,random,io,unittest,ast
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E076/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E076_preregistration.json');m=load(out/'manifest.json');freeze=load(out/'selected_keys.json');es=load(out/'evaluation_started.json');assert m['status']=='search_complete' and reg['frozen_utc']<m['created_utc']<freeze['frozen_utc']<es['created_utc'];assert es['freeze_sha256']==sha(out/'selected_keys.json') and es['evaluator_sha256']==sha('tools/evaluate_constrained_type_search.py') and es['module_sha256']==sha('src/statistics/constrained_evaluation.py')
for p,h in {**reg['input_hashes'],**m['hashes'],**m['requests'],**m['truth_files'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256']}.items():assert sha(p)==h,p
assert len(m['jobs'])==8 and len(m['processes'])==32;totals=Counter()
for job in m['jobs']:
 rr=load(out/'replay'/f"{job['name']}.json");assert rr['status']=='pass' and rr['request_sha256']==sha(job['request']) and rr['verifier_sha256']==sha('tools/verify_constrained_search_job.py') and rr['replay_sha256']==sha('tools/replay_bag_search_v3.py');totals.update(rr['counts'])
for process in m['processes']:assert process['exit_code']==0 and process['output_sha256']==sha(process['output'])
# Source core is pure request arithmetic, with no evaluation I/O.
core=(ROOT/'src/models/bag_key_search_v3.py').read_text(encoding='utf-8');assert all(x not in core for x in ['read_text(', 'open(', 'evaluation_', '71000']);old=(ROOT/'src/models/bag_key_search_v2.py').read_text(encoding='utf-8');old_ast={n.name:n for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};new_ast={n.name:n for n in ast.parse(core).body if isinstance(n,ast.FunctionDef)}
for name in ['encode_counts','invert']:assert ast.dump(old_ast[name],include_attributes=False)==ast.dump(new_ast[name],include_attributes=False)
VIEWS=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];LANGS=['Arabic','English','Hebrew','Latin'];candidates=[];expected_freeze=[]
for job in m['jobs']:
 for start in range(4):
  path=out/f"search_{job['name']}_{start}.json.gz";r=json.loads(gzip.decompress(path.read_bytes()));assert r['view']==job['view'] and r['start']==start;candidates.append(dict(arm=job['arm'],view=job['view'],job=job['name'],branch=job['branch'],start=start,type_hits=r['final_score'],key=r['final_key'],output=path.relative_to(ROOT).as_posix(),sha256=sha(path)))
for arm,view in [('U',v) for v in VIEWS]+[('C','HE_FINAL')]:expected_freeze.append(min([r for r in candidates if r['arm']==arm and r['view']==view],key=lambda r:(-r['type_hits'],-1 if r['branch'] is None else r['branch'],r['start'])))
assert freeze['rows']==expected_freeze
for c in candidates:c['selected']=any(c['job']==r['job'] and c['start']==r['start'] for r in freeze['rows'])
for r in load('results/E072/v1/selected_keys.json')['rows']:candidates.append(dict(arm='O',view=r['view'],job='O_'+r['view'],branch=None,start=r['start'],selected=True,key=r['key'],type_hits=None))
old_ids=defaultdict(set)
for path in ['results/E055/v1/selected_blocks.jsonl.gz','results/E057/v1/selected_blocks.jsonl.gz']:
 for r in readgz(path):
  for b in r['blocks']:old_ids[r['view']].update(b['token_ids'])
truths={r['view']:r for r in load(out/'evaluation_keys.json')};stage_rows={};alphabets={};lexicons={};ids=0
for vi,(v,lang) in enumerate(zip(VIEWS,LANGS)):
 req=load(f'results/E071/v1/request_{v}.json');a=req['alphabet'];truth=list(range(len(a)));random.Random(71000+vi).shuffle(truth);assert truths[v]==dict(view=v,alphabet=a,cipher_to_plain_indices=truth);inverse={a[j]:chr(0xE000+i) for i,j in enumerate(truth)}
 for e in ['E071','E072']:old_ids[v].update(r['token_id'] for r in readgz(f'results/{e}/v1/evaluation_{v}.jsonl.gz'))
 expected=[]
 for book in ['NUM','DEU']:
  full=[(r['verse_id'],t) for r in readgz(f'results/E055/v1/{lang}_{book}_tokens.jsonl.gz') for t in r['tokens'] if t['eligible'] and t['outputs'][v]];assert len(full)>=7000
  for pos in range(6000,7000):
   verse,t=full[pos];target=t['outputs'][v];assert t['token_id'] not in old_ids[v] and set(target)<=set(a);expected.append(dict(token_id=t['token_id'],target=target,verse_id=verse,position=pos,view=v,book=book,block=pos//500,ciphertext=''.join(inverse[ch] for ch in target)))
 assert expected==readgz(out/f'evaluation_{v}.jsonl.gz');est=readgz(out/f'estimation_{v}.jsonl.gz');assert est==readgz(f'results/E071/v1/estimation_{v}.jsonl.gz');assert not {r['token_id'] for r in expected}&{r['token_id'] for r in est};stage_rows[v]=dict(estimation=est,evaluation=expected);ids+=len(est)+len(expected);alphabets[v]=a;d=defaultdict(list)
 for w in req['fit_words']:
  count=Counter(w['word']);d[tuple(count[ch] for ch in a)].append((w['count'],w['word']))
 lexicons[v]={vec:[w for n,w in sorted(rr,key=lambda t:(-t[0],t[1]))] for vec,rr in d.items()}
results=[];predictions=[];blocks=[];prediction_checks=0
for c in candidates:
 v=c['view'];a=alphabets[v];key=c['key'];truth=truths[v]['cipher_to_plain_indices'];d=lexicons[v];meta={field:c[field] for field in ['arm','view','branch','start','job','selected']};good=[x==y for x,y in zip(key,truth)];k=len(a)
 def evaluate(rows):
  global prediction_checks
  pp=[];bag_hits={};cc=Counter();violations=0
  for r in rows:
   ct=Counter(ord(ch)-0xE000 for ch in r['ciphertext']);cc.update(ct);vec=[0]*k
   for i,n in ct.items():vec[key[i]]+=n
   cs=d.get(tuple(vec),[]);tc=Counter(r['target']);base=d.get(tuple(tc[ch] for ch in a),[]);pred=cs[0] if cs else '<UNK>';ref=base[0] if base else '<UNK>';hit=bool(cs);bag_hits[tuple(sorted(ct.items()))]=hit;pp.append(dict(token_id=r['token_id'],book=r['book'],block=r['block'],bag_hit=hit,prediction=pred,correct=pred==r['target'],correct_key_hit=bool(base),correct_key_prediction=ref,correct_key_correct=bool(base) and ref==r['target'],oracle_target_present=r['target'] in base));prediction_checks+=1
   if v=='HE_FINAL':violations+=sum(n for ch,n in zip(a,vec) if ord(ch) in [1498,1501,1503,1507,1509])>1
  counts=dict(n=len(pp),**{f:sum(p[f] for p in pp) for f in ['bag_hit','correct','correct_key_hit','correct_key_correct','oracle_target_present']},type_hits=sum(bag_hits.values()),bag_types=len(bag_hits));acc=dict(alphabet_size=k,correct_symbols=sum(good),observed_symbols=len(cc),correct_observed_symbols=sum(good[i] for i in cc),characters=sum(cc.values()),correct_characters=sum(n*good[i] for i,n in cc.items()),unobserved_symbols=[i for i in range(k) if i not in cc],exact_key=all(good))
  return dict(counts=counts,key_accuracy=acc,final_count_violations=violations if v=='HE_FINAL' else None),pp
 for stage,rows in stage_rows[v].items():
  metrics,pp=evaluate(rows);results.append(dict(**meta,stage=stage,**metrics));predictions += [dict(**meta,stage=stage,**p) for p in pp]
  if stage=='estimation' and c['arm']!='O':assert metrics['counts']['type_hits']==c['type_hits']
  for book,block in sorted(set((r['book'],r['block']) for r in rows)):
   bm,_=evaluate([r for r in rows if r['book']==book and r['block']==block]);blocks.append(dict(**meta,stage=stage,book=book,block=block,**bm))
assert results==load(out/'evaluation.json') and blocks==load(out/'block_evaluation.json') and predictions==readgz(out/'predictions.jsonl.gz')
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(x) for x in ['tests.test_constrained_type_search','tests.test_constrained_type_request','tests.test_constrained_evaluation','tests.test_bag_key_search','tests.test_search_budget','tests.test_type_weighting']]);stream=io.StringIO();t=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue());assert t.wasSuccessful();dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_constrained_type_search.py'),job_verifier_sha256=sha('tools/verify_constrained_search_job.py'),replay_sha256=sha('tools/replay_bag_search_v3.py'),tests=t.testsRun,prior_unique_hash_checks=len(prior),token_ids=ids,candidate_keys=len(candidates),prediction_rows=len(predictions),prediction_checks_including_blocks=prediction_checks,block_rows=len(blocks),search_starts=32,replay=dict(totals),main_holdout_used=False));print(load(out/'validation.json'),flush=True)
