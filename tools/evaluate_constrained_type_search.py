"""E076 materializes the new interval only after all arm selections are frozen."""
import sys,json,gzip
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz
from src.statistics.separate_passage import VIEWS,LANGS,select,make_lexicon
from src.statistics.constrained_evaluation import metrics
out=ROOT/'results/E076/v1';assert not (out/'evaluation_started.json').exists();freeze=load(out/'selected_keys.json');manifest=load(out/'manifest.json');assert manifest['status']=='search_complete' and len(freeze['rows'])==5
for r in freeze['rows']:assert sha(r['output'])==r['sha256']
dump(out/'evaluation_started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(out/'selected_keys.json'),evaluator_sha256=sha('tools/evaluate_constrained_type_search.py'),module_sha256=sha('src/statistics/constrained_evaluation.py')))
truth={r['view']:r for r in load(out/'evaluation_keys.json')};old={v:set() for v in VIEWS}
for path in ['results/E055/v1/selected_blocks.jsonl.gz','results/E057/v1/selected_blocks.jsonl.gz']:
 for r in readgz(path):
  if r['view'] in old:
   for b in r['blocks']:old[r['view']].update(b['token_ids'])
for v in VIEWS:
 for e in ['E071','E072']:old[v].update(r['token_id'] for r in readgz(f'results/{e}/v1/evaluation_{v}.jsonl.gz'))
 a=truth[v]['alphabet'];inverse={a[j]:chr(0xE000+i) for i,j in enumerate(truth[v]['cipher_to_plain_indices'])};rows=[]
 for book in ['NUM','DEU']:
  rr=select(readgz(f'results/E055/v1/{LANGS[v]}_{book}_tokens.jsonl.gz'),v,6000,7000);assert not old[v].intersection(r['token_id'] for r in rr);assert all(set(r['target'])<=set(a) for r in rr)
  for r in rr:r.update(view=v,book=book,block=r['position']//500,ciphertext=''.join(inverse[c] for c in r['target']))
  rows+=rr
 savegz(out/f'evaluation_{v}.jsonl.gz',rows)
candidates=[]
for job in manifest['jobs']:
 chosen=next(r for r in freeze['rows'] if r['arm']==job['arm'] and r['view']==job['view'])
 for start in range(4):
  path=out/f"search_{job['name']}_{start}.json.gz";r=json.loads(gzip.decompress(path.read_bytes()));candidates.append(dict(arm=job['arm'],view=job['view'],branch=job['branch'],start=start,job=job['name'],selected=job['name']==chosen['job'] and start==chosen['start'],key=r['final_key'],objective_score=r['final_score']))
for r in load('results/E072/v1/selected_keys.json')['rows']:candidates.append(dict(arm='O',view=r['view'],branch=None,start=r['start'],job='O_'+r['view'],selected=True,key=r['key'],objective_score=r['estimation_hits']))
results=[];predictions=[];blocks=[]
for c in candidates:
 v=c['view'];req=load(f'results/E071/v1/request_{v}.json');lex=make_lexicon(req['fit_words']);a=req['alphabet'];key=c['key'];correct_key=truth[v]['cipher_to_plain_indices'];meta={k:c[k] for k in ['arm','view','branch','start','job','selected']}
 for stage in ['estimation','evaluation']:
  rows=readgz(out/f'{stage}_{v}.jsonl.gz');m,pred=metrics(rows,key,a,correct_key,lex,hebrew=v=='HE_FINAL');results.append(dict(**meta,stage=stage,**m));predictions += [dict(**meta,stage=stage,**p) for p in pred]
  for book,block in sorted(set((r['book'],r['block']) for r in rows)):
   block_rows=[r for r in rows if r['book']==book and r['block']==block];bm,_=metrics(block_rows,key,a,correct_key,lex,hebrew=v=='HE_FINAL');blocks.append(dict(**meta,stage=stage,book=book,block=block,**bm))
  if stage=='estimation':assert m['counts']['bag_hit' if c['arm']=='O' else 'type_hits']==c['objective_score']
dump(out/'evaluation.json',results);dump(out/'block_evaluation.json',blocks);savegz(out/'predictions.jsonl.gz',predictions);dump(out/'evaluation_complete.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),candidate_keys=len(candidates),prediction_rows=len(predictions),selected_evaluation=[r for r in results if r['selected'] and r['stage']=='evaluation']));print(load(out/'evaluation_complete.json'),flush=True)
