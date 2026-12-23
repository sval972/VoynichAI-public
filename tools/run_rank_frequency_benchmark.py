"""E057 disjoint source-ledgered query batch and three fixed feature families."""
import sys,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.corpus.control_views import VIEWS
from src.statistics.multiplicity_benchmark import PANELS,calibrate,summarize
from src.statistics.rank_frequency_benchmark import FAMILIES,feature,infer,support
reg=load('data/metadata/E057_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
prior=prior_checks();out=ROOT/'results/E057/v1';assert not out.exists();out.mkdir(parents=True);start=time.perf_counter();paths=['src/statistics/rank_frequency_benchmark.py','tests/test_rank_frequency_benchmark.py','tools/run_rank_frequency_benchmark.py'];dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),native_text_accessed=False));old=readgz('results/E055/v1/selected_blocks.jsonl.gz');selected=[]
for path in sorted(reg['input_hashes']):
 if not path.endswith('_tokens.jsonl.gz'):continue
 rows=readgz(path);lang,book,role=rows[0]['candidate'],rows[0]['book'],rows[0]['role']
 for view in VIEWS[lang]:
  available=[(t['token_id'],t['outputs'][view]) for r in rows for t in r['tokens'] if t['eligible'] and t['outputs'][view]];assert len(available)>=4000,(view,book,'selection support failure');prior_ids={i for s in old if s['view']==view and s['book']==book for b in s['blocks'] for i in b['token_ids']};chosen=[]
  for begin in range(2000,4000,500):
   portion=available[begin:begin+500];assert not (prior_ids&{p[0] for p in portion});chosen.append(dict(index=begin//500,token_ids=[p[0] for p in portion],words=[p[1] for p in portion]))
  selected.append(dict(candidate=lang,book=book,role=role,view=view,layer_path=path,layer_sha256=reg['input_hashes'][path],available=len(available),blocks=chosen))
savegz(out/'selected_blocks.jsonl.gz',selected);fits={};queries={};invariance=[]
for view in sorted({s['view'] for s in old}):
 words=[w for s in old if s['view']==view and s['role']=='fit' for b in s['blocks'] for w in b['words']];fits[view]=feature(words);sets=[('fit',words)]
 for s in selected:
  if s['view']==view:
   for b in s['blocks']:
    key=f"{view}|{s['book']}|{b['index']}";queries[key]=dict(view=view,truth=s['candidate'],book=s['book'],role=s['role'],block=b['index'],feature=feature(b['words']));sets.append((key,b['words']))
 for key,words in sets:
  original=feature(words);mapping={c:chr(0xe000+i) for i,c in enumerate(sorted(set(''.join(words))))}
  # Private-use symbols are intentional anonymization; compare mathematical features,
  # not the acquisition-layer isalpha support flag.
  for changed in ([w[::-1] for w in words],[''.join(sorted(w)) for w in words],[''.join(mapping[c] for c in w) for w in words]):
   f=feature(changed);assert f['partition']==original['partition'] and f['rank_counts']==original['rank_counts'] and f['characters']==original['characters']
  invariance.append(dict(view=view,key=key,words=len(words),reversed=True,sorted=True,bijective=True))
dump(out/'features.json',dict(candidates=fits,queries=queries));dump(out/'invariance.json',invariance);configs={}
for panel,views in PANELS.items():
 candidates={l:fits[v] for l,v in views.items()}
 for family in FAMILIES:
  rows=[]
  for key,q in sorted(queries.items()):
   if q['view']==views[q['truth']]:rows.append(dict(query_id=key,truth=q['truth'],book=q['book'],role=q['role'],block=q['block'],closed=infer(q['feature'],candidates,family),absent=infer(q['feature'],{k:v for k,v in candidates.items() if k!=q['truth']},family)))
  calrows=[r for r in rows if r['role']=='calibration'];ev=[r for r in rows if r['role']=='evaluation'];cal=calibrate(calrows);configs[panel+'|'+family]=dict(panel=panel,family=family,calibration=cal,calibration_summary=summarize(calrows,cal),evaluation_summary=summarize(ev,cal),by_language={l:summarize([r for r in ev if r['truth']==l],cal) for l in views},by_book={b:summarize([r for r in ev if r['book']==b],cal) for b in ['NUM','DEU']},rows=rows);print(panel,family,'cal',sum(r['closed']['prediction']==r['truth'] for r in calrows),'eval',sum(r['closed']['prediction']==r['truth'] for r in ev),'threshold',cal['threshold'],flush=True)
common=[]
for panel in PANELS:
 for role in ['calibration','evaluation']:
  arrays={f:{r['query_id']:r for r in configs[panel+'|'+f]['rows'] if r['role']==role} for f in FAMILIES};keys=sorted(k for k in arrays['PARTITION'] if all(arrays[f][k]['closed']['scorable'] for f in FAMILIES));common.append(dict(panel=panel,role=role,query_ids=keys,scorable=len(keys),correct={f:sum(arrays[f][k]['closed']['prediction']==arrays[f][k]['truth'] for k in keys) for f in FAMILIES}))
dump(out/'results.json',dict(status='complete_pending_independent_verification',configurations=configs,common_support=common,elapsed_seconds=time.perf_counter()-start,native_interpretation_ready=False,native_text_accessed=False,adaptive_within_book_followup=True));print('complete',time.perf_counter()-start)
