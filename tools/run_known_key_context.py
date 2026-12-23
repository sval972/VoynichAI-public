"""E064 fresh exact-arithmetic run; no native inputs."""
import sys,time,platform
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.models.known_key_context import WordModel,segments,verse_key,decode,UNK
out=ROOT/'results/E064/v1';assert not out.exists();reg=load('data/metadata/E064_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
prior=prior_checks();start=time.perf_counter();out.mkdir(parents=True)
paths=list(reg['input_hashes'])+['data/metadata/E064_preregistration.json',reg['protocol'],'src/models/known_key_context.py','tests/test_known_key_context.py','tools/run_known_key_context.py']
dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},python=platform.python_version(),prior_unique_hash_checks=len(prior),main_holdout_used=False))
fitting=defaultdict(list)
for s in readgz('results/E055/v1/selected_blocks.jsonl.gz'):
 if s['role']=='fit':
  for b in s['blocks']:fitting[s['view']].extend(words for key,words in segments(b['words'],b['token_ids']))
models={v:WordModel(seq) for v,seq in fitting.items()};dump(out/'models.json',{v:m.state() for v,m in sorted(models.items())})
blocks=defaultdict(list)
for r in readgz('results/E063/v1/occurrences.jsonl.gz'):blocks[(r['batch'],r['view'],r['book'],r['block'])].append(r)
predictions=[];segment_rows=[]
for key,rows in blocks.items():
 chunks=[]
 for row in rows:
  vk=verse_key(row['token_id'])
  if not chunks or chunks[-1][0]!=vk:chunks.append((vk,[]))
  chunks[-1][1].append(row)
 for si,(vk,chunk) in enumerate(chunks):
  candidates=[[c['word'] for c in r['candidates']] or [UNK] for r in chunk];decoded=decode(models[key[1]],candidates);sid='|'.join(map(str,key))+f'|segment{si}'
  segment_rows.append(dict(id=sid,batch=key[0],view=key[1],book=key[2],block=key[3],verse_key=vk,occurrence_ids=[r['id'] for r in chunk],candidates=candidates,**decoded))
  for row,u,b in zip(chunk,decoded['unigram'],decoded['bigram']):
   predictions.append(dict(id=row['id'],segment=sid,batch=row['batch'],view=row['view'],book=row['book'],role=row['role'],block=row['block'],token_index=row['token_index'],token_id=row['token_id'],target=row['target'],category=row['category'],target_in_vocabulary=row['target_in_vocabulary'],unigram=u,bigram=b,unigram_correct=u==row['target'],bigram_correct=b==row['target']))
savegz(out/'segments.jsonl.gz',segment_rows);savegz(out/'predictions.jsonl.gz',predictions);summary=[]
for fields in [('view','batch','book','block'),('view','batch','book'),('view','batch'),('view',)]:
 groups=defaultdict(list)
 for row in predictions:groups[tuple(row[k] for k in fields)].append(row)
 for key,rows in sorted(groups.items()):
  n=len(rows);u=sum(r['unigram_correct'] for r in rows);b=sum(r['bigram_correct'] for r in rows);ceil=sum(r['target_in_vocabulary'] for r in rows);gains=sum(not r['unigram_correct'] and r['bigram_correct'] for r in rows);losses=sum(r['unigram_correct'] and not r['bigram_correct'] for r in rows);assert b-u==gains-losses and max(u,b)<=ceil
  cats={}
  for cat in ('no_candidate','unique_correct','unique_wrong','ambiguous_target_present','ambiguous_target_absent'):
   rr=[r for r in rows if r['category']==cat];cats[cat]=dict(n=len(rr),unigram_correct=sum(r['unigram_correct'] for r in rr),bigram_correct=sum(r['bigram_correct'] for r in rr))
  summary.append(dict(level='|'.join(fields),**dict(zip(fields,key)),n=n,oracle_ceiling=ceil,unigram_correct=u,bigram_correct=b,gains=gains,regressions=losses,changed=sum(r['unigram']!=r['bigram'] for r in rows),no_candidate=cats['no_candidate']['n'],ambiguous_target_present=cats['ambiguous_target_present']['n'],oracle_deficit=ceil-b,categories=cats))
dump(out/'summaries.json',summary);size=sum(p.stat().st_size for p in out.iterdir());assert size<100_000_000
run=dict(status='complete',fit_entries=sum(m.n for m in models.values()),fit_segments=sum(map(len,fitting.values())),query_occurrences=len(predictions),query_segments=len(segment_rows),tied_segments=sum(s['optimal_paths']>1 for s in segment_rows),summary_rows=len(summary),elapsed_seconds=time.perf_counter()-start,output_bytes=size,main_holdout_used=False);dump(out/'run.json',run);print(run)
