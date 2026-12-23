"""E074 independent count-vector scores, candidate evaluation and selection."""
import sys,json,gzip,io,unittest,itertools
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E074/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E074_preregistration.json');st=load(out/'started.json')
for p,h in {**reg['input_hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256'],'tools/run_type_weighting.py':st['runner_sha256'],'src/statistics/type_weighting.py':st['module_sha256']}.items():assert sha(p)==h
assert st['created_utc']>reg['frozen_utc'];cr=load(out/'candidates.json');nr=readgz(out/'neighbors.jsonl.gz');summary=load(out/'summary.json');prior_neighbors={(r['view'],tuple(r['pair'])):r for r in readgz('results/E073/v1/neighbors.jsonl.gz')};truths={r['view']:r for r in load('results/E071/v1/evaluation_keys.json')};expected_c=[];expected_n=[];expected_selection=[];expected_neighborhoods=[];checks=0
for v in ['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']:
 req=load(f'results/E071/v1/request_{v}.json');a=req['alphabet'];k=len(a);truth=truths[v]['cipher_to_plain_indices'];d=defaultdict(list)
 def vector(w):c=Counter(w);return tuple(c[x] for x in a)
 for r in req['fit_words']:d[vector(r['word'])].append((r['count'],r['word']))
 for vec in d:d[vec]=[w for n,w in sorted(d[vec],key=lambda x:(-x[0],x[1]))]
 stages=dict(estimation=readgz(f'results/E071/v1/estimation_{v}.jsonl.gz'),evaluation1=readgz(f'results/E071/v1/evaluation_{v}.jsonl.gz'),evaluation2=readgz(f'results/E072/v1/evaluation_{v}.jsonl.gz'));hist={s:Counter(vector(r['target']) for r in rr) for s,rr in stages.items()}
 def transform(vec,p):
  result=[0]*k
  for i,n in enumerate(vec):result[p[i]]+=n
  return tuple(result)
 def sc(h,p):
  hits=[n for vec,n in h.items() if transform(vec,p) in d]
  return dict(types=len(h),occurrences=sum(h.values()),type_hits=len(hits),occurrence_hits=sum(hits))
 keys=[(None,None,truth)]
 for e,budget in [('E071',5000),('E072',50000)]:
  for start in range(4):keys.append((budget,start,json.loads(gzip.decompress((ROOT/f'results/{e}/v1/search_{v}_{start}.json.gz').read_bytes()))['final_key']))
 for budget,start,key in keys:
  assert sorted(key)==list(range(k));p=[key[truth.index(i)] for i in range(k)]
  for stage,rows in stages.items():
   counts=Counter()
   for row in rows:
    vec=vector(row['target']);cand=d.get(transform(vec,p),[]);base=d.get(vec,[]);counts.update(dict(bag_hit=int(bool(cand)),correct=int(bool(cand) and cand[0]==row['target']),correct_key_hit=int(bool(base)),correct_key_correct=int(bool(base) and base[0]==row['target']),oracle_target_present=int(row['target'] in base)));checks+=1
   expected_c.append(dict(view=v,budget=budget,start=start,key=key,stage=stage,scores=sc(hist[stage],p),counts=dict(n=len(rows),**counts)))
 rr=[r for r in expected_c if r['view']==v];eligible=sorted([r for r in rr if r['stage']=='estimation' and r['budget'] is not None],key=lambda r:(-r['scores']['type_hits'],r['budget'],r['start']));chosen=eligible[0];expected_selection.append(dict(view=v,budget=chosen['budget'],start=chosen['start'],unique_search_keys=len({tuple(key) for budget,start,key in keys if budget is not None}),stages={r['stage']:dict(scores=r['scores'],counts=r['counts']) for r in rr if r['budget']==chosen['budget'] and r['start']==chosen['start']}))
 baseline={s:sc(h,list(range(k))) for s,h in hist.items()}
 for i,j in itertools.combinations(range(k),2):
  stagescores={}
  for stage,h in hist.items():
   hits=[]
   for vec,n in h.items():
    changed=list(vec);changed[i],changed[j]=changed[j],changed[i]
    if tuple(changed) in d:hits.append(n)
   stagescores[stage]=dict(types=len(h),occurrences=sum(h.values()),type_hits=len(hits),occurrence_hits=sum(hits));assert sum(hits)==prior_neighbors[v,(i,j)]['hits'][stage]
  expected_n.append(dict(view=v,pair=[i,j],stages=stagescores,delta={s:{measure:stagescores[s][measure]-baseline[s][measure] for measure in ['type_hits','occurrence_hits']} for s in stagescores}))
 nn=[r for r in expected_n if r['view']==v];expected_neighborhoods.append(dict(view=v,neighbors=len(nn),stages={s:{measure:dict(better=sum(r['delta'][s][measure]>0 for r in nn),tied=sum(r['delta'][s][measure]==0 for r in nn),worse=sum(r['delta'][s][measure]<0 for r in nn),max_delta=max(r['delta'][s][measure] for r in nn)) for measure in ['type_hits','occurrence_hits']} for s in hist}));print(dict(view=v,verified=True),flush=True)
assert cr==expected_c and nr==expected_n and summary['selected']==expected_selection and summary['neighborhoods']==expected_neighborhoods
# Every old-budget result and every new-budget result on its own source evaluation interval also matches the sealed original records.
for e,budget,stage in [('E071',5000,'evaluation1'),('E072',50000,'evaluation2')]:
 for row in load(f'results/{e}/v1/evaluation.json'):
  if e=='E072' and row['budget']!=budget:continue
  source_stage='estimation' if row['stage']=='estimation' else stage;new=next(r for r in cr if r['view']==row['view'] and r['budget']==budget and r['start']==row['start'] and r['stage']==source_stage);assert new['counts']==row['counts']
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_type_weighting');stream=io.StringIO();t=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue());assert t.wasSuccessful();dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_type_weighting.py'),tests=t.testsRun,prior_unique_hash_checks=len(prior),candidate_stage_rows=len(cr),candidate_occurrence_checks=checks,true_key_neighbors=len(nr),staged_neighbor_scores=len(nr)*3,main_holdout_used=False));print(load(out/'validation.json'),flush=True)
