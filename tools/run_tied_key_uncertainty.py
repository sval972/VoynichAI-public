"""Registered E077 finite-pool uncertainty diagnostic; no search or new text."""
import sys,json,gzip
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz
from src.statistics.separate_passage import make_lexicon
from src.statistics.tied_key_uncertainty import outcomes,summarize
out=ROOT/'results/E077/v1';assert not out.exists();out.mkdir(parents=True)
reg=load('data/metadata/E077_preregistration.json')
for p,h in reg['input_hashes'].items():assert sha(p)==h,p
m=load('results/E076/v1/manifest.json');selected=load('results/E076/v1/selected_keys.json')['rows'];pools=[]
for s in selected:
 runs=[]
 for j in m['jobs']:
  if (j['arm'],j['view'])!=(s['arm'],s['view']):continue
  for start in range(4):
   r=json.loads(gzip.decompress((ROOT/f"results/E076/v1/search_{j['name']}_{start}.json.gz").read_bytes()));runs.append(dict(job=j['name'],start=start,score=r['final_score'],key=r['final_key']))
 best=max(r['score'] for r in runs);tied=[r for r in runs if r['score']==best];groups=defaultdict(list)
 for r in tied:groups[tuple(r['key'])].append(dict(job=r['job'],start=r['start']))
 keys=[dict(key=list(k),runs=v) for k,v in sorted(groups.items())];assert s['key'] in [r['key'] for r in keys]
 pools.append(dict(arm=s['arm'],view=s['view'],best_score=best,total_runs=len(runs),tied_runs=len(tied),primary=s['key'],keys=keys))
dump(out/'pools.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),rows=pools))
truths={r['view']:r for r in load('results/E076/v1/evaluation_keys.json')};predictions=[];summaries=[];blocks=[];symbols=[]
for pool in pools:
 arm,v=pool['arm'],pool['view'];req=load(f'results/E071/v1/request_{v}.json');a=req['alphabet'];lex=make_lexicon(req['fit_words']);vocab={x['word'] for x in req['fit_words']};keys=[r['key'] for r in pool['keys']];truth=truths[v]['cipher_to_plain_indices'];sets=[sorted({k[i] for k in keys}) for i in range(len(a))]
 symbols.append(dict(arm=arm,view=v,pool_keys=len(keys),tied_runs=pool['tied_runs'],true_key_in_pool=truth in keys,stable_symbols=sum(len(s)==1 for s in sets),variable_symbols=sum(len(s)>1 for s in sets),stable_wrong_symbols=sum(len(s)==1 and s[0]!=t for s,t in zip(sets,truth)),mappings=[dict(cipher_index=i,plain_indices=s,plain_symbols=[a[j] for j in s],true_index=truth[i]) for i,s in enumerate(sets)]))
 for stage in ['estimation','evaluation']:
  rows=[]
  for r in readgz(f'results/E076/v1/{stage}_{v}.jsonl.gz'):
   p=dict(arm=arm,view=v,stage=stage,token_id=r['token_id'],book=r['book'],block=r['block'],target=r['target'],**outcomes(r['ciphertext'],keys,pool['primary'],a,lex));rows.append(p)
  predictions+=rows
  for policy in ['primary','consensus','singleton']:
   summaries.append(dict(arm=arm,view=v,stage=stage,policy=policy,**summarize(rows,policy,vocab)))
   for book,block in sorted({(r['book'],r['block']) for r in rows}):blocks.append(dict(arm=arm,view=v,stage=stage,policy=policy,book=book,block=block,**summarize([r for r in rows if (r['book'],r['block'])==(book,block)],policy,vocab)))
dump(out/'symbols.json',symbols);dump(out/'summary.json',summaries);dump(out/'blocks.json',blocks);savegz(out/'predictions.jsonl.gz',predictions);dump(out/'manifest.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E077_preregistration.json'),runner_sha256=sha('tools/run_tied_key_uncertainty.py'),module_sha256=sha('src/statistics/tied_key_uncertainty.py'),pool_sha256=sha(out/'pools.json'),rows=len(predictions),main_holdout_used=False));print(json.dumps(dict(symbols=[{k:v for k,v in r.items() if k!='mappings'} for r in symbols],evaluation=[r for r in summaries if r['stage']=='evaluation']),indent=2))
