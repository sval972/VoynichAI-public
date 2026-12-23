"""Independent E064 full-path rational inference and population reconstruction."""
import sys,io,unittest,itertools
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E064/v1';assert not (out/'validation.json').exists();reg=load('data/metadata/E064_preregistration.json');start=load('results/E064/v1/started.json');prior=prior_checks();assert start['created_utc']>reg['frozen_utc']
for p,h in {**reg['input_hashes'],**start['hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256']}.items():assert sha(p)==h
selected=readgz('results/E055/v1/selected_blocks.jsonl.gz');seq=defaultdict(list)
for s in selected:
 if s['role']!='fit':continue
 assert s['book'] in ('GEN','EXO')
 for b in s['blocks']:
  for key,g in itertools.groupby(zip(b['words'],b['token_ids']),key=lambda pair:tuple(pair[1].split('|')[:3])):seq[s['view']].append([w for w,tid in g])
models={}
for view,ss in seq.items():
 words=Counter(itertools.chain.from_iterable(ss));trans=Counter((a,b) for s in ss for a,b in zip(['<BOS>']+s,s));contexts=Counter()
 for (a,b),n in trans.items():contexts[a]+=n
 models[view]=dict(n=sum(words.values()),k=len(words)+1,words=dict(sorted(words.items())),contexts=dict(sorted(contexts.items())),transitions=[[a,b,n] for (a,b),n in sorted(trans.items())])
assert models==load('results/E064/v1/models.json')
trans={v:{(a,b):n for a,b,n in m['transitions']} for v,m in models.items()}
@lru_cache(None)
def probability(v,a,b):
 m=models[v];u=F(2*m['words'].get(b,0)+1,2*m['n']+m['k']);return (trans[v].get((a,b),0)+20*u)/(m['contexts'].get(a,0)+20)
source=readgz('results/E063/v1/occurrences.jsonl.gz');expected_segments=[]
for key,g in itertools.groupby(source,key=lambda r:(r['batch'],r['view'],r['book'],r['block'])):
 for si,(vk,group) in enumerate(itertools.groupby(g,key=lambda r:'|'.join(r['token_id'].split('|')[:3]))):
  rows=list(group);expected_segments.append((key,si,vk,rows))
actual_segments=readgz('results/E064/v1/segments.jsonl.gz');assert len(actual_segments)==len(expected_segments);predictions=[];probchecks=0
for (key,si,vk,rows),actual in zip(expected_segments,actual_segments):
 v=key[1];candidates=[[c['word'] for c in r['candidates']] or ['<UNK>'] for r in rows];sid='|'.join(map(str,key))+f'|segment{si}';states={'<BOS>':(F(1),(),1)};uni=[]
 for allowed in candidates:
  uni.append(sorted(allowed,key=lambda w:(-models[v]['words'].get(w,0),w))[0]);new={}
  for w in allowed:
   options=[(score*probability(v,previous,w),path+(w,),ways) for previous,(score,path,ways) in states.items()];probchecks+=len(options);best=max(score for score,path,ways in options);ties=[(path,ways) for score,path,ways in options if score==best];new[w]=(best,min((path for path,ways in ties),key=lambda p:p[::-1]),sum(ways for path,ways in ties))
  states=new
 best=max(score for score,path,ways in states.values());ties=[(path,ways) for score,path,ways in states.values() if score==best];path=list(min((path for path,ways in ties),key=lambda p:p[::-1]));ways=sum(count for p,count in ties)
 expected=dict(id=sid,batch=key[0],view=v,book=key[2],block=key[3],verse_key=vk,occurrence_ids=[r['id'] for r in rows],candidates=candidates,unigram=uni,bigram=path,best_probability=[best.numerator,best.denominator],optimal_paths=ways);assert actual==expected,sid
 for r,u,b,allowed in zip(rows,uni,path,candidates):
  assert u in allowed and b in allowed
  if len(allowed)==1:assert u==b
  if r['category'] in ('no_candidate','unique_wrong','ambiguous_target_absent'):assert u!=r['target'] and b!=r['target']
  if r['category']=='unique_correct':assert u==b==r['target']
  predictions.append(dict(id=r['id'],segment=sid,batch=r['batch'],view=r['view'],book=r['book'],role=r['role'],block=r['block'],token_index=r['token_index'],token_id=r['token_id'],target=r['target'],category=r['category'],target_in_vocabulary=r['target_in_vocabulary'],unigram=u,bigram=b,unigram_correct=u==r['target'],bigram_correct=b==r['target']))
assert predictions==readgz('results/E064/v1/predictions.jsonl.gz') and len(predictions)==96000
summary=[]
for fields in [('view','batch','book','block'),('view','batch','book'),('view','batch'),('view',)]:
 buckets=defaultdict(list)
 for row in predictions:buckets[tuple(row[k] for k in fields)].append(row)
 for key,rows in sorted(buckets.items()):
  n=len(rows);u=sum(r['unigram']==r['target'] for r in rows);b=sum(r['bigram']==r['target'] for r in rows);ceiling=sum(r['target_in_vocabulary'] for r in rows);gains=sum(r['unigram']!=r['target']==r['bigram'] for r in rows);losses=sum(r['unigram']==r['target']!=r['bigram'] for r in rows);assert b-u==gains-losses and max(u,b)<=ceiling
  categories={cat:dict(n=sum(r['category']==cat for r in rows),unigram_correct=sum(r['category']==cat and r['unigram']==r['target'] for r in rows),bigram_correct=sum(r['category']==cat and r['bigram']==r['target'] for r in rows)) for cat in ('no_candidate','unique_correct','unique_wrong','ambiguous_target_present','ambiguous_target_absent')}
  summary.append(dict(level='|'.join(fields),**dict(zip(fields,key)),n=n,oracle_ceiling=ceiling,unigram_correct=u,bigram_correct=b,gains=gains,regressions=losses,changed=sum(r['unigram']!=r['bigram'] for r in rows),no_candidate=categories['no_candidate']['n'],ambiguous_target_present=categories['ambiguous_target_present']['n'],oracle_deficit=ceiling-b,categories=categories))
assert summary==load('results/E064/v1/summaries.json')
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_known_key_context');stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue(),encoding='utf-8');assert result.wasSuccessful()
run=load('results/E064/v1/run.json');assert run['query_segments']==len(actual_segments) and run['fit_segments']==sum(map(len,seq.values())) and run['tied_segments']==sum(s['optimal_paths']>1 for s in actual_segments)
dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_known_key_context.py'),tests=result.testsRun,prior_unique_hash_checks=len(prior),query_occurrences=len(predictions),query_segments=len(actual_segments),probability_products=probchecks,summary_rows=len(summary),main_holdout_used=False));print(load('results/E064/v1/validation.json'))
