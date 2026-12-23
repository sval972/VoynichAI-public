"""E056 independent equality-group features and exact distance/decision audit."""
import sys,io,unittest
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
reg=load('data/metadata/E056_preregistration.json');prior=prior_checks();assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
start=load('results/E056/v1/started.json');assert start['created_utc']>reg['frozen_utc']
for p,h in start['hashes'].items():assert sha(p)==h
blocks=readgz('results/E055/v1/selected_blocks.jsonl.gz');saved=load('results/E056/v1/features.json');result=load('results/E056/v1/results.json');invariance=load('results/E056/v1/invariance.json');word_checks=0;distance_checks=0
# Equality classes constructed by comparing positions, independent of Counter(word).
def features(words):
 global word_checks
 lengths={};hist={str(n):{} for n in range(2,7)}
 for w in words:
  word_checks+=1;n=str(len(w));lengths[n]=lengths.get(n,0)+1
  if n not in hist:continue
  left=set(range(len(w)));groups=[]
  while left:
   i=min(left);equal={j for j in left if w[j]==w[i]};groups.append(len(equal));left-=equal
  key=','.join(str(x) for x in sorted(groups,reverse=True));hist[n][key]=hist[n].get(key,0)+1
 return dict(tokens=len(words),length_counts=lengths,histograms=hist)
fits={};queries={};inv_expected=[]
for view in sorted({b['view'] for b in blocks}):
 words=sum([b2['words'] for b in blocks if b['view']==view and b['role']=='fit' for b2 in b['blocks']],[]);fits[view]=features(words);sets=[('fit',words)]
 for b in blocks:
  if b['view']==view and b['role']!='fit':
   for block in b['blocks']:
    key=f"{view}|{b['book']}|{block['index']}";queries[key]=dict(view=view,truth=b['candidate'],book=b['book'],role=b['role'],block=block['index'],feature=features(block['words']));sets.append((key,block['words']))
 for key,words in sets:
  f=features(words);mapping={c:chr(0xe000+i) for i,c in enumerate(sorted(set(''.join(words))))}
  for transformed in ([w[::-1] for w in words],[''.join(sorted(w)) for w in words],[''.join(mapping[c] for c in w) for w in words]):assert features(transformed)==f
  inv_expected.append(dict(view=view,key=key,words=len(words),reversed=True,sorted=True,bijective=True))
assert saved==dict(candidates=fits,queries=queries) and inv_expected==invariance
panels={'PRIMARY':['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'],'FINAL_FOLDED':['AR_LETTERS','EN_LETTERS','HE_FOLDED','LA_EXPANDED'],'ABJAD':['AR_LETTERS','EN_ABJAD','HE_FOLDED','LA_ABJAD'],'LITERAL':['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_LITERAL']};languages=['Arabic','English','Hebrew','Latin']
def support(f,floor):return min(f['length_counts'].get(str(n),0) for n in range(2,7))>=floor
def infer(q,candidates):
 global distance_checks
 if not support(q,5) or not all(support(c,50) for c in candidates.values()):return dict(scorable=False,distances={},nearest=[],prediction=None,minimum=None)
 ds={}
 for lang,c in candidates.items():
  # TV = 1 - shared probability mass, separately for each length.
  score=F(0)
  for n in map(str,range(2,7)):
   p=q['histograms'][n];r=c['histograms'][n];shared=sum((min(F(p[k],sum(p.values())),F(r[k],sum(r.values()))) for k in set(p)&set(r)),F(0));score+=(1-shared)/5
  ds[lang]=score;distance_checks+=1
 low=min(ds.values());winners=sorted(l for l,d in ds.items() if d==low)
 return dict(scorable=True,distances={k:str(v) for k,v in ds.items()},nearest=winners,prediction=winners[0] if len(winners)==1 else None,minimum=str(low))
def summary(rows,cal):
 threshold=F(cal['threshold']) if cal['threshold'] is not None else None
 def accept(r):return threshold is not None and r['prediction'] is not None and F(r['minimum'])<=threshold
 count=len(rows);coverage=sum(r['closed']['scorable'] for r in rows);correct=sum(r['closed']['prediction']==r['truth'] for r in rows);ac=sum(accept(r['closed']) and r['closed']['prediction']==r['truth'] for r in rows);aw=sum(accept(r['closed']) and r['closed']['prediction']!=r['truth'] for r in rows);fa=sum(accept(r['absent']) for r in rows);conf=Counter((r['truth'],r['closed']['prediction'] or ('unscorable' if not r['closed']['scorable'] else 'tie')) for r in rows)
 return dict(queries=count,scorable=coverage,unique_correct=correct,accepted_correct=ac,accepted_wrong=aw,unaccepted=count-ac-aw,absent_false_accepts=fa,confusion=[dict(truth=a,predicted=b,count=c) for (a,b),c in sorted(conf.items())],pass_gate=cal['pass_gate'] and count==32 and coverage==32 and ac==32 and aw==0 and fa==0)
for name,vs in panels.items():
 views=dict(zip(languages,vs));candidates={l:fits[v] for l,v in views.items()};p=result['panels'][name];assert p['candidate_support']=={l:support(f,50) for l,f in candidates.items()};expected=[]
 for key,q in sorted(queries.items()):
  if q['view']==views[q['truth']]:expected.append(dict(query_id=key,truth=q['truth'],book=q['book'],role=q['role'],block=q['block'],closed=infer(q['feature'],candidates),absent=infer(q['feature'],{k:v for k,v in candidates.items() if k!=q['truth']})))
 assert p['rows']==expected;calrows=[r for r in expected if r['role']=='calibration'];evalrows=[r for r in expected if r['role']=='evaluation'];assert len(calrows)==16 and len(evalrows)==32
 if not all(r['closed']['scorable'] and r['absent']['scorable'] for r in calrows):cal=dict(pass_gate=False,reason='support_or_count_failure',threshold=None)
 elif not all(r['closed']['prediction']==r['truth'] for r in calrows):cal=dict(pass_gate=False,reason='closed_rank_failure',threshold=None)
 else:
  upper=max(F(r['closed']['minimum']) for r in calrows);lower=min(F(r['absent']['minimum']) for r in calrows);okay=upper<lower;cal=dict(pass_gate=okay,reason='strict_calibration_separation' if okay else 'no_strict_distance_separation',threshold=str((upper+lower)/2) if okay else None,max_known=str(upper),min_absent=str(lower))
 assert p['calibration']==cal and p['calibration_summary']==summary(calrows,cal) and p['evaluation_summary']==summary(evalrows,cal)
 assert p['by_language']=={l:summary([r for r in evalrows if r['truth']==l],cal) for l in languages};assert p['by_book']=={b:summary([r for r in evalrows if r['book']==b],cal) for b in ['NUM','DEU']}
assert result['native_interpretation_ready']==result['panels']['PRIMARY']['evaluation_summary']['pass_gate'] and result['native_text_accessed'] is False
stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_multiplicity_benchmark');test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(ROOT/'results/E056/v1/test_output.txt').write_text(stream.getvalue(),encoding='utf-8');assert test.wasSuccessful();v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),word_feature_checks=word_checks,candidate_features=len(fits),query_features=len(queries),invariance_sets=len(invariance),exact_distances=distance_checks,panel_query_decisions=192,tests=test.testsRun,verifier_sha256=sha('tools/verify_multiplicity_benchmark.py'),native_text_accessed=False);dump(ROOT/'results/E056/v1/validation.json',v);print(v)
