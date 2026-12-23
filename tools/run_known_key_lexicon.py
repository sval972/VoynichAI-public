"""Run preregistered E063 once; no native inputs."""
import sys,time,platform
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.statistics.known_key_lexicon import bag,lexicon,classify,fit_and_queries,summarize
out=ROOT/'results/E063/v1';assert not out.exists()
reg=load('data/metadata/E063_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
prior=prior_checks();start=time.perf_counter();out.mkdir(parents=True)
paths=list(reg['input_hashes'])+['data/metadata/E063_preregistration.json',reg['protocol'],'src/statistics/known_key_lexicon.py','tests/test_known_key_lexicon.py','tools/run_known_key_lexicon.py']
dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},python=platform.python_version(),prior_unique_hash_checks=len(prior),main_holdout_used=False))
fit,queries=fit_and_queries(readgz('results/E055/v1/selected_blocks.jsonl.gz'),readgz('results/E057/v1/selected_blocks.jsonl.gz'))
lexicons={v:lexicon(s['words']) for v,s in fit.items()}
lexrows=[dict(view=v,bag=b,candidates=cs) for v,g in sorted(lexicons.items()) for b,cs in sorted(g.items())]
savegz(out/'lexicons.jsonl.gz',lexrows)
rows=[]
for q in queries:
 for i,(word,tid) in enumerate(zip(q['words'],q['token_ids'])):
  b=bag(word);cs=lexicons[q['view']].get(b,[]);cat,present=classify(word,cs)
  meta={k:v for k,v in q.items() if k not in ('words','token_ids')}
  rows.append(dict(**meta,id=f"{q['batch']}|{q['view']}|{q['book']}|{q['block']}|{i}",token_index=i,token_id=tid,target=word,bag=b,candidates=cs,category=cat,target_in_vocabulary=present))
assert len(rows)==96000
savegz(out/'occurrences.jsonl.gz',rows)
summaries=[]
for fields in [('view','batch','book','block'),('view','batch','book'),('view','batch'),('view',)]:
 groups=defaultdict(list)
 for row in rows:groups[tuple(row[k] for k in fields)].append(row)
 for key,group in sorted(groups.items()):
  view=key[0];g=lexicons[view]
  summaries.append(dict(level='|'.join(fields),**dict(zip(fields,key)),fit_tokens=len(fit[view]['words']),fit_types=sum(map(len,g.values())),fit_bags=len(g),**summarize(group)))
dump(out/'summaries.json',summaries)
size=sum(p.stat().st_size for p in out.iterdir());assert size<100_000_000
dump(out/'run.json',dict(status='complete',query_occurrences=len(rows),fit_entries=sum(len(s['words']) for s in fit.values()),lexicon_bags=len(lexrows),summary_rows=len(summaries),elapsed_seconds=time.perf_counter()-start,output_bytes=size,main_holdout_used=False))
print(load('results/E063/v1/run.json'))
