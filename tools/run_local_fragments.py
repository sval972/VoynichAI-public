"""Checkpointed candidate-only E101 evaluation. No query plaintext target access."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from datetime import datetime,timezone
import sys,subprocess,time
root=Path.cwd();sys.path.insert(0,str(root));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import dump,load,sha,readgz,savegz
from tools.run_selected_key_order import model
from src.statistics.local_fragments import VIEWS,CONDITIONS,FAMILIES,actual_orders,reorder,metrics,reference_orders
from src.statistics.context_score import rational_hash,normalized_log_ratio,ranks
from src.models.known_key_context import decode
OUT=root/'results/E101/v1'
def prepare():
 assert not OUT.exists();reg=load('data/metadata/E101_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 test=subprocess.run([sys.executable,'-m','unittest','tests.test_local_fragments','tests.test_context_score'],check=True,capture_output=True,text=True);OUT.mkdir(parents=True);(OUT/'requests').mkdir();(OUT/'tests.txt').write_text(test.stdout+test.stderr,encoding='utf-8');audit=[]
 for view in VIEWS:
  req=readgz(f'results/E097/v1/requests/{view}_U.jsonl.gz')
  for condition in CONDITIONS:
   orders=actual_orders(req,view,condition);rr=[];group=defaultdict(Counter);k=1 if condition=='NATURAL' else int(condition.split('_')[0][1:])
   for r,p in zip(req,orders):
    q=reorder(r,p);assert sorted(zip(r['token_ids'],r['lengths'],map(tuple,r['candidates'])))==sorted(zip(q['token_ids'],q['lengths'],map(tuple,q['candidates'])));rr.append(q);group[r['group']].update(metrics(r,p,k))
   savegz(OUT/'requests'/f'{view}_{condition}.jsonl.gz',rr);audit.append(dict(view=view,condition=condition,actual_orders=orders,groups={g:dict(v) for g,v in group.items()},token_candidate_multiset_unchanged=True,key_selection_inputs_unchanged=True))
 dump(OUT/'construction.json',audit);paths=[p.relative_to(root).as_posix() for p in (OUT/'requests').iterdir()]+['results/E101/v1/construction.json','src/statistics/local_fragments.py','tools/run_local_fragments.py','tests/test_local_fragments.py'];dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths}));print('Prepared',len(audit),'requests',flush=True)
def evaluate(view,condition,family):
 out=OUT/f'{view}_{condition}_{family}';freeze=load(OUT/'frozen.json')
 for p,h in freeze['hashes'].items():assert sha(p)==h
 if (out/'completed.json').exists():
  for p,h in load(out/'completed.json')['hashes'].items():assert sha(p)==h
  return
 assert not out.exists();out.mkdir();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')));start=time.perf_counter();req=readgz(OUT/'requests'/f'{view}_{condition}.jsonl.gz');m=model(view);assert m.state()==load('results/E079/v1/models.json')[view];groups=sorted({r['group'] for r in req});pu={g:Fraction(1) for g in groups};ns=Counter();prods={g:[] for g in groups};paths=[];scores=[];unknown=Counter()
 for r in req:pu[r['group']]*=Fraction(*r['unigram_probability']);ns[r['group']]+=len(r['token_ids']);unknown[r['group']]+=sum(c==['<UNK>'] for c in r['candidates'])
 for rep in range(100):
  prod={g:Fraction(1) for g in groups}
  for r,p in zip(req,reference_orders(req,view,condition,family,rep)):
   dec=decode(m,[r['candidates'][i] for i in p]);paths.append(dict(repetition=rep,segment=r['segment'],order=p,bigram=dec['bigram'],best_probability=dec['best_probability'],optimal_paths=dec['optimal_paths']));prod[r['group']]*=Fraction(*dec['best_probability'])
  for g in groups:prods[g].append(prod[g]);scores.append(dict(repetition=rep,group=g,n=ns[g],context_probability_sha256=rational_hash(prod[g]),unigram_probability_sha256=rational_hash(pu[g]),score=normalized_log_ratio(prod[g],pu[g],ns[g])))
 rr=[dict(view=view,condition=condition,family=family,group=g,unknown=unknown[g],**ranks(prods[g],pu[g],ns[g])) for g in groups];savegz(out/'paths.jsonl.gz',paths);savegz(out/'group_scores.jsonl.gz',scores);dump(out/'ranks.json',rr);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=time.perf_counter()-start,paths=len(paths),word_predictions=sum(ns.values())*100,hashes={p.relative_to(root).as_posix():sha(p) for p in out.iterdir() if p.is_file()}));print(view,condition,family,[r['rank_numerator'] for r in rr],flush=True)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else evaluate(*sys.argv[1:4])
