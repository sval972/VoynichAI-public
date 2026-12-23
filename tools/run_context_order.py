"""E079 checkpointed fixed context/order control experiment."""
import sys,json,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,sha,dump,readgz,savegz
from src.models.known_key_context import WordModel,decode
from src.statistics.context_order import segments,permutations,summarize
from src.statistics.separate_passage import VIEWS,LANGS,select,make_lexicon
out=ROOT/'results/E079/v1';phase=sys.argv[1]
def models():return {v:WordModel([[r['target'] for r in rr] for key,rr in segments(readgz(f'results/E078/v1/fitting_{v}.jsonl.gz'))]) for v in VIEWS}
if phase=='prepare':
 assert not out.exists();reg=load('data/metadata/E079_preregistration.json')
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 out.mkdir(parents=True);(out/'groups').mkdir();ms=models();dump(out/'models.json',{v:m.state() for v,m in ms.items()});paths=['tools/run_context_order.py','src/statistics/context_order.py','src/models/known_key_context.py','src/models/context_path_reference.py','tests/test_context_order.py','data/metadata/E079_preregistration.json','results/E079/v1/models.json'];dump(out/'frozen.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths}));print('models frozen',flush=True)
elif phase=='evaluate':
 freeze=load(out/'frozen.json')
 for p,h in freeze['hashes'].items():assert sha(p)==h,p
 if not (out/'evaluation_started.json').exists():
  dump(out/'evaluation_started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(out/'frozen.json')))
  truth={r['view']:r for r in load('results/E076/v1/evaluation_keys.json')}
  for v in VIEWS:
   forbidden={r['token_id'] for r in readgz(f'results/E078/v1/fitting_{v}.jsonl.gz')}
   for path in ['results/E055/v1/selected_blocks.jsonl.gz','results/E057/v1/selected_blocks.jsonl.gz']:
    for row in readgz(path):
     if row['view']==v:
      for b in row['blocks']:forbidden.update(b['token_ids'])
   for e in ['E071','E072','E076','E078']:forbidden.update(r['token_id'] for r in readgz(f'results/{e}/v1/evaluation_{v}.jsonl.gz'))
   forbidden.update(r['token_id'] for r in readgz(f'results/E071/v1/estimation_{v}.jsonl.gz'));a=truth[v]['alphabet'];inverse={a[j]:chr(0xE000+i) for i,j in enumerate(truth[v]['cipher_to_plain_indices'])};rows=[]
   for book in ['NUM','DEU']:
    rr=select(readgz(f'results/E055/v1/{LANGS[v]}_{book}_tokens.jsonl.gz'),v,8000,9000)
    for r in rr:
     assert r['token_id'] not in forbidden and set(r['target'])<=set(a);r.update(view=v,book=book,block=r['position']//500,ciphertext=''.join(inverse[ch] for ch in r['target']))
    rows+=rr
   savegz(out/f'evaluation_{v}.jsonl.gz',rows)
  dump(out/'query_ready.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={f'results/E079/v1/evaluation_{v}.jsonl.gz':sha(out/f'evaluation_{v}.jsonl.gz') for v in VIEWS}))
 assert (out/'query_ready.json').exists(),'Interrupted query preparation; retain incomplete files for explicit recovery.'
 for p,h in load(out/'query_ready.json')['hashes'].items():assert sha(p)==h
 ms=models();assert {v:m.state() for v,m in ms.items()}==load(out/'models.json');truth={r['view']:r for r in load('results/E076/v1/evaluation_keys.json')};selected={r['view']:r['key'] for r in load('results/E076/v1/selected_keys.json')['rows'] if r['arm']=='U'};dicts={r['view']:make_lexicon(r['words']) for r in load('results/E078/v1/dictionaries.json') if r['dictionary']=='expanded'};summary=[];blocks=[]
 for vi,v in enumerate(VIEWS):
  chunks=segments(readgz(out/f'evaluation_{v}.jsonl.gz'));a=truth[v]['alphabet']
  for arm,key in [('primary',selected[v]),('oracle',truth[v]['cipher_to_plain_indices'])]:
   for rep in range(10):
    stem=f'{v}_{arm}_{rep}';done=out/'groups'/f'{stem}.json';predpath=out/'groups'/f'{stem}_predictions.jsonl.gz';segpath=out/'groups'/f'{stem}_segments.jsonl.gz'
    if done.exists():
     rr=load(done)
     for p,h in rr['hashes'].items():assert sha(p)==h
     summary.append(rr['summary']);blocks+=rr['blocks'];continue
    start=time.perf_counter();assert not predpath.exists() and not segpath.exists();orders=permutations(chunks,vi,rep);pred=[];segs=[]
    for si,((sk,rr),order) in enumerate(zip(chunks,orders)):
     perm=[rr[i] for i in order];cs=[]
     for r in perm:
      bag=''.join(sorted(a[key[ord(ch)-0xE000]] for ch in r['ciphertext']));cs.append(sorted(dicts[v].get(bag,[])) or ['<UNK>'])
     dec=decode(ms[v],cs);segs.append(dict(segment=si,source_token_ids=[r['token_id'] for r in rr],order=order,candidates=cs,**dec))
     for r,c,u,b in zip(perm,cs,dec['unigram'],dec['bigram']):pred.append(dict(view=v,arm=arm,repetition=rep,segment=si,token_id=r['token_id'],book=r['book'],block=r['block'],target=r['target'],candidates=c,unigram=u,bigram=b))
    s=dict(view=v,arm=arm,repetition=rep,**summarize(pred));bb=[dict(view=v,arm=arm,repetition=rep,book=book,block=block,**summarize([r for r in pred if (r['book'],r['block'])==(book,block)])) for book,block in sorted({(r['book'],r['block']) for r in pred})];savegz(predpath,pred);savegz(segpath,segs);dump(done,dict(created_utc=datetime.now(timezone.utc).isoformat(),summary=s,blocks=bb,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in [predpath,segpath]},elapsed_seconds=time.perf_counter()-start));summary.append(s);blocks+=bb
   print(v,arm,'complete',flush=True)
 dump(out/'summary.json',summary);dump(out/'blocks.json',blocks);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),groups=len(summary),prediction_rows=sum(r['n'] for r in summary),main_holdout_used=False));print([r for r in summary if r['repetition']==0],flush=True)
else:raise ValueError(phase)
