"""E065 exhaustive local key objective experiment."""
import sys,time,platform,itertools
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.statistics.key_swap import bag,swap_bag,choose,score,compare
out=ROOT/'results/E065/v1';assert not out.exists();reg=load('data/metadata/E065_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
prior=prior_checks();start=time.perf_counter();out.mkdir(parents=True);paths=list(reg['input_hashes'])+['data/metadata/E065_preregistration.json',reg['protocol'],'src/statistics/key_swap.py','tests/test_key_swap.py','tools/run_key_swap.py'];dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},python=platform.python_version(),prior_unique_hash_checks=len(prior),main_holdout_used=False))
lex=defaultdict(dict)
for r in readgz('results/E063/v1/lexicons.jsonl.gz'):lex[r['view']][tuple(tuple(x) for x in r['bag'])]=r['candidates']
query=readgz('results/E063/v1/occurrences.jsonl.gz');blocks=defaultdict(list)
for r in query:blocks[(r['view'],r['batch'],r['book'],r['block'])].append(r)
alphabets={v:sorted({ch for b in g for ch,n in b}) for v,g in lex.items()};pairs={v:list(itertools.combinations(a,2)) for v,a in alphabets.items()};assert sum(map(len,pairs.values()))<10000;inventories={}
for v,a in sorted(alphabets.items()):
 words=[r['target'] for r in query if r['view']==v];unknown=Counter(ch for w in words for ch in w if ch not in a);inventories[v]=dict(alphabet=a,pairs=pairs[v],query_only_characters=dict(sorted(unknown.items())),query_only_character_occurrences=sum(unknown.values()),query_words_with_nonfit_characters=sum(any(ch not in a for ch in w) for w in words))
dump(out/'inventories.json',inventories)
cache={}
for v,g in lex.items():
 types={r['target'] for r in query if r['view']==v}
 for pair in pairs[v]:
  values={}
  for w in types:
   b=bag(w);new=swap_bag(b,pair);cs=g.get(new,[]);values[w]=(int(bool(cs)),int(choose(cs)==w),int(new!=b))
  cache[(v,pair)]=values
identities=[];swaps=[]
for key,rows in sorted(blocks.items()):
 v=key[0];meta=dict(zip(('view','batch','book','block'),key));counts=Counter(r['target'] for r in rows);base=score(counts,lex[v]);identities.append(dict(**meta,**base))
 for pair in pairs[v]:
  values=cache[(v,pair)];sums=[sum(n*values[w][i] for w,n in counts.items()) for i in range(3)];assert sums[1]<=base['correct'];swaps.append(dict(**meta,pair=list(pair),n=len(rows),hits=sums[0],correct=sums[1],changed_bags=sums[2]))
assert len(swaps)<250000
savegz(out/'block_swaps.jsonl.gz',swaps);dump(out/'block_identity.json',identities);summaries=[];aggregate=[]
for fields in [('view','batch','book','block'),('view','batch','book'),('view','batch'),('view',)]:
 bases=defaultdict(lambda:Counter());sg=defaultdict(lambda:defaultdict(lambda:Counter()))
 for r in identities:
  key=tuple(r[k] for k in fields)
  for name in ('n','hits','correct','changed_bags'):bases[key][name]+=r[name]
 for r in swaps:
  key=tuple(r[k] for k in fields);pair=tuple(r['pair'])
  for name in ('n','hits','correct','changed_bags'):sg[key][pair][name]+=r[name]
 for key,base in sorted(bases.items()):
  rr=[dict(pair=list(pair),**dict(c)) for pair,c in sorted(sg[key].items())];meta=dict(level='|'.join(fields),**dict(zip(fields,key)));summaries.append(dict(**meta,**compare(base,rr)))
  if len(fields)<4:aggregate.extend(dict(**meta,**r) for r in rr)
savegz(out/'aggregate_swaps.jsonl.gz',aggregate);dump(out/'summaries.json',summaries);size=sum(p.stat().st_size for p in out.iterdir());assert size<100_000_000
run=dict(status='complete',pairs=sum(map(len,pairs.values())),block_key_rows=len(swaps),aggregate_key_rows=len(aggregate),summary_rows=len(summaries),query_occurrences=len(query),elapsed_seconds=time.perf_counter()-start,output_bytes=size,main_holdout_used=False);dump(out/'run.json',run);print(run)
