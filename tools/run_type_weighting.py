"""E074 rescore only fixed keys and one-swap truth neighborhoods."""
import sys,itertools,gzip,json,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz
from src.statistics.dictionary_counterexample import dictionary,weighted_bags,plain_permutation
from src.statistics.type_weighting import scores,select_candidate
from src.statistics.separate_passage import decode,summarize
out=ROOT/'results/E074/v1';assert not out.exists();reg=load('data/metadata/E074_preregistration.json')
for p,h in reg['input_hashes'].items():assert sha(p)==h
out.mkdir(parents=True);start=time.perf_counter();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),runner_sha256=sha('tools/run_type_weighting.py'),module_sha256=sha('src/statistics/type_weighting.py')))
truths={r['view']:r for r in load('results/E071/v1/evaluation_keys.json')};candidates=[];neighbors=[];selections=[];neighborhoods=[]
for v in ['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']:
 req=load(f'results/E071/v1/request_{v}.json');a=req['alphabet'];truth=truths[v]['cipher_to_plain_indices'];lex=dictionary(req['fit_words']);stages=dict(estimation=readgz(f'results/E071/v1/estimation_{v}.jsonl.gz'),evaluation1=readgz(f'results/E071/v1/evaluation_{v}.jsonl.gz'),evaluation2=readgz(f'results/E072/v1/evaluation_{v}.jsonl.gz'));bags={s:weighted_bags(rr) for s,rr in stages.items()};keys=[(None,None,truth)]
 for e,budget in [('E071',5000),('E072',50000)]:
  for st in range(4):r=json.loads(gzip.decompress((ROOT/f'results/{e}/v1/search_{v}_{st}.json.gz').read_bytes()));keys.append((budget,st,r['final_key']))
 for budget,st,key in keys:
  for stage,rows in stages.items():candidates.append(dict(view=v,budget=budget,start=st,key=key,stage=stage,scores=scores(bags[stage],plain_permutation(truth,key),a,lex),counts=summarize(decode(rows,key,a,lex))))
 rr=[r for r in candidates if r['view']==v];chosen=select_candidate(rr);selections.append(dict(view=v,budget=chosen['budget'],start=chosen['start'],unique_search_keys=len({tuple(key) for budget,st,key in keys if budget is not None}),stages={r['stage']:dict(scores=r['scores'],counts=r['counts']) for r in rr if r['budget']==chosen['budget'] and r['start']==chosen['start']}))
 identity=list(range(len(a)));base={s:scores(b,identity,a,lex) for s,b in bags.items()}
 for i,j in itertools.combinations(range(len(a)),2):
  p=identity[:];p[i],p[j]=p[j],p[i];ss={s:scores(b,p,a,lex) for s,b in bags.items()};neighbors.append(dict(view=v,pair=[i,j],stages=ss,delta={s:{measure:ss[s][measure]-base[s][measure] for measure in ['type_hits','occurrence_hits']} for s in ss}))
 nn=[r for r in neighbors if r['view']==v];neighborhoods.append(dict(view=v,neighbors=len(nn),stages={s:{measure:dict(better=sum(r['delta'][s][measure]>0 for r in nn),tied=sum(r['delta'][s][measure]==0 for r in nn),worse=sum(r['delta'][s][measure]<0 for r in nn),max_delta=max(r['delta'][s][measure] for r in nn)) for measure in ['type_hits','occurrence_hits']} for s in bags}));print(dict(view=v,complete=True),flush=True)
dump(out/'candidates.json',candidates);savegz(out/'neighbors.jsonl.gz',neighbors);dump(out/'summary.json',dict(selected=selections,neighborhoods=neighborhoods,run_seconds=time.perf_counter()-start));print(load(out/'summary.json'),flush=True)
