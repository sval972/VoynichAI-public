"""E073 exact post-result decomposition; no optimization or new corpus selection."""
import sys,itertools,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.statistics.dictionary_counterexample import *
VIEWS=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];out=ROOT/'results/E073/v1';assert not out.exists();reg=load('data/metadata/E073_preregistration.json')
for p,h in reg['input_hashes'].items():assert sha(p)==h
out.mkdir(parents=True);start=time.perf_counter();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),runner_sha256=sha('tools/run_dictionary_counterexample.py'),module_sha256=sha('src/statistics/dictionary_counterexample.py')))
truths={r['view']:r for r in load('results/E071/v1/evaluation_keys.json')};selected={e:{r['view']:r for r in load(f'results/{e}/v1/selected_keys.json')['rows']} for e in ['E071','E072']};decompositions=[];events=[];paths=[];neighbors=[];keys=[]
for v in VIEWS:
 req=load(f'results/E071/v1/request_{v}.json');a=req['alphabet'];k=len(a);truth=truths[v]['cipher_to_plain_indices'];lex=dictionary(req['fit_words']);stages=dict(estimation=readgz(f'results/E071/v1/estimation_{v}.jsonl.gz'),evaluation1=readgz(f'results/E071/v1/evaluation_{v}.jsonl.gz'),evaluation2=readgz(f'results/E072/v1/evaluation_{v}.jsonl.gz'));bags={s:weighted_bags(rr) for s,rr in stages.items()};identity=list(range(k));base={s:permutation_hits(b,identity,a,lex) for s,b in bags.items()}
 for e in ['E071','E072']:
  key=selected[e][v]['key'];p=plain_permutation(truth,key);keys.append(dict(view=v,source=e,start=selected[e][v]['start'],plain_permutation=p,cycles_indices=cycles(p),cycles_symbols=[[a[i] for i in c] for c in cycles(p)]))
  for stage,rows in stages.items():
   d,ee=decompose(rows,truth,key,a,lex);decompositions.append(dict(view=v,source=e,stage=stage,**d));events += [dict(row,view=v,source=e,stage=stage) for row in ee]
  for step,r in enumerate(canonical_path(truth,key)):
   p=plain_permutation(truth,r['key']);paths.append(dict(view=v,source=e,step=step,key=r['key'],swap=r['swap'],hits={s:permutation_hits(b,p,a,lex) for s,b in bags.items()}))
 for i,j in itertools.combinations(range(k),2):
  p=identity[:];p[i],p[j]=p[j],p[i];table=str.maketrans({a[i]:a[j],a[j]:a[i]});hits={s:permutation_hits(b,p,a,lex) for s,b in bags.items()};changed={s:sum(n for w,n in b.items() if ''.join(sorted(w.translate(table)))!=w) for s,b in bags.items()};neighbors.append(dict(view=v,pair=[i,j],symbols=[a[i],a[j]],hits=hits,delta={s:h-base[s] for s,h in hits.items()},changed_occurrences=changed))
 print(dict(view=v,complete=True),flush=True)
dump(out/'decompositions.json',decompositions);dump(out/'key_cycles.json',keys);dump(out/'paths.json',paths);savegz(out/'changed_occurrences.jsonl.gz',events);savegz(out/'neighbors.jsonl.gz',neighbors)
summary=[]
for v in VIEWS:
 rr=[r for r in neighbors if r['view']==v]
 summary.append(dict(view=v,neighbors=len(rr),stages={s:dict(better=sum(r['delta'][s]>0 for r in rr),tied=sum(r['delta'][s]==0 for r in rr),worse=sum(r['delta'][s]<0 for r in rr),max_delta=max(r['delta'][s] for r in rr),structurally_unchanged=sum(r['changed_occurrences'][s]==0 for r in rr)) for s in ['estimation','evaluation1','evaluation2']}))
dump(out/'summary.json',dict(neighborhoods=summary,selected=[{k:v for k,v in r.items() if k!='type_counts'} for r in decompositions],run_seconds=time.perf_counter()-start));print(load(out/'summary.json')['neighborhoods'],flush=True)
