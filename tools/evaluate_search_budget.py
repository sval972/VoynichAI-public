"""E072 final evaluation begins only after score-selected keys are frozen."""
import sys,gzip,json
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz
from src.statistics.separate_passage import *
out=ROOT/'results/E072/v1';assert not (out/'evaluation_started.json').exists();freeze=load(out/'selected_keys.json');assert len(freeze['rows'])==4
for r in freeze['rows']:assert sha(r['output'])==r['sha256']
dump(out/'evaluation_started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(out/'selected_keys.json'),evaluator_sha256=sha('tools/evaluate_search_budget.py'),module_sha256=sha('src/statistics/separate_passage.py')))
truth={r['view']:r for r in load(out/'evaluation_keys.json')};old={v:set() for v in VIEWS}
for path in ['results/E055/v1/selected_blocks.jsonl.gz','results/E057/v1/selected_blocks.jsonl.gz']:
 for r in readgz(path):
  if r['view'] in old:
   for b in r['blocks']:old[r['view']].update(b['token_ids'])
for v in VIEWS:old[v].update(r['token_id'] for r in readgz(f'results/E071/v1/evaluation_{v}.jsonl.gz'))
allrows=[]
for v in VIEWS:
 a=truth[v]['alphabet'];inverse={a[j]:chr(0xE000+i) for i,j in enumerate(truth[v]['cipher_to_plain_indices'])};rows=[]
 for book in ['NUM','DEU']:
  block=select(readgz(f'results/E055/v1/{LANGS[v]}_{book}_tokens.jsonl.gz'),v,5000,6000);assert not old[v].intersection(r['token_id'] for r in block);assert all(set(r['target'])<=set(a) for r in block)
  for r in block:r.update(view=v,book=book,block=r['position']//500,ciphertext=''.join(inverse[c] for c in r['target']))
  rows+=block
 assert not set(r['token_id'] for r in rows).intersection(r['token_id'] for r in readgz(out/f'estimation_{v}.jsonl.gz'));savegz(out/f'evaluation_{v}.jsonl.gz',rows);allrows+=rows
summaries=[];predictions=[];blocks=[]
for v in VIEWS:
 req=load(out/f'request_{v}.json');lex=make_lexicon(req['fit_words']);a=req['alphabet'];correct_key=truth[v]['cipher_to_plain_indices'];selected=next(r for r in freeze['rows'] if r['view']==v)['start']
 old_selected=next(r for r in load('results/E071/v1/selected_keys.json')['rows'] if r['view']==v)
 for budget,start in [(50000,s) for s in range(4)]+[(5000,old_selected['start'])]:
  search_path=out/f'search_{v}_{start}.json.gz' if budget==50000 else ROOT/f'results/E071/v1/search_{v}_{start}.json.gz'
  search=json.loads(gzip.decompress(search_path.read_bytes()));key=search['final_key']
  for stage,rows in [('estimation',readgz(out/f'estimation_{v}.jsonl.gz')),('evaluation',[r for r in allrows if r['view']==v])]:
   pred=decode(rows,key,a,lex);summaries.append(dict(view=v,start=start,selected=(start==selected if budget==50000 else True),budget=budget,stage=stage,counts=summarize(pred),key_accuracy=key_accuracy(rows,key,correct_key)));predictions += [dict(r,view=v,start=start,stage=stage,budget=budget) for r in pred]
   for book,block in sorted(set((r['book'],r['block']) for r in pred)):blocks.append(dict(view=v,start=start,stage=stage,budget=budget,book=book,block=block,counts=summarize([r for r in pred if r['book']==book and r['block']==block])))
   if stage=='estimation':assert sum(r['bag_hit'] for r in pred)==search['final_score']
dump(out/'evaluation.json',summaries);dump(out/'block_evaluation.json',blocks);savegz(out/'predictions.jsonl.gz',predictions);dump(out/'evaluation_complete.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),rows=len(allrows),predictions=len(predictions),selected_results=[r for r in summaries if r['selected']]))
print(json.dumps([r for r in summaries if r['selected']],ensure_ascii=True),flush=True)
