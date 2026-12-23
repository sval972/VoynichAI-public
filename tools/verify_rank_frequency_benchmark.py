"""E057 independent selection, count-by-search, exact overlap, and decision audit."""
import sys,io,unittest
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
reg=load('data/metadata/E057_preregistration.json');prior=prior_checks();assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
start=load('results/E057/v1/started.json');assert start['created_utc']>reg['frozen_utc']
for p,h in start['hashes'].items():assert sha(p)==h
old=readgz('results/E055/v1/selected_blocks.jsonl.gz');selected=readgz('results/E057/v1/selected_blocks.jsonl.gz');saved=load('results/E057/v1/features.json');results=load('results/E057/v1/results.json');inv=load('results/E057/v1/invariance.json');expected_selection=[];selected_checks=0
views={'Hebrew':['HE_FINAL','HE_FOLDED'],'Arabic':['AR_LETTERS'],'English':['EN_LETTERS','EN_ABJAD'],'Latin':['LA_LITERAL','LA_EXPANDED','LA_ABJAD']}
for path in sorted(reg['input_hashes']):
 if not path.endswith('_tokens.jsonl.gz'):continue
 rows=readgz(path);lang,book,role=rows[0]['candidate'],rows[0]['book'],rows[0]['role']
 for view in views[lang]:
  eligible=[]
  for row in rows:
   for t in row['tokens']:
    if t['eligible'] and t['outputs'][view]:eligible.append((t['token_id'],t['outputs'][view]))
  assert len(eligible)>=4000;prior_ids={i for s in old if s['view']==view and s['book']==book for b in s['blocks'] for i in b['token_ids']};chosen=[]
  for index in range(4,8):
   part=eligible[index*500:(index+1)*500];ids=[i for i,w in part];assert len(ids)==500 and len(set(ids))==500 and not (set(ids)&prior_ids);chosen.append(dict(index=index,token_ids=ids,words=[w for i,w in part]));selected_checks+=len(ids)
  expected_selection.append(dict(candidate=lang,book=book,role=role,view=view,layer_path=path,layer_sha256=reg['input_hashes'][path],available=len(eligible),blocks=chosen))
assert selected==expected_selection and len(selected)==24
word_checks=0
# Direct count-by-search is independent of production Counter implementation.
def feature(words):
 global word_checks
 lengths={};hist={str(n):{} for n in range(2,7)}
 for word in words:
  word_checks+=1;n=str(len(word));lengths[n]=lengths.get(n,0)+1
  if n in hist:
   counts=sorted([word.count(c) for c in set(word)],reverse=True);key=','.join(map(str,counts));hist[n][key]=hist[n].get(key,0)+1
 text=''.join(words);ranks=sorted([text.count(c) for c in set(text)],reverse=True)
 return dict(partition=dict(tokens=len(words),length_counts=lengths,histograms=hist),rank_counts=ranks,characters=len(text),nonempty_letter_words=all(w and w.isalpha() for w in words))
fits={};queries={};invariance=[]
for view in sorted({s['view'] for s in old}):
 words=[w for s in old if s['view']==view and s['role']=='fit' for b in s['blocks'] for w in b['words']];fits[view]=feature(words);sets=[('fit',words)]
 for s in selected:
  if s['view']==view:
   for b in s['blocks']:
    key=f"{view}|{s['book']}|{b['index']}";queries[key]=dict(view=view,truth=s['candidate'],book=s['book'],role=s['role'],block=b['index'],feature=feature(b['words']));sets.append((key,b['words']))
 for key,words in sets:
  original=feature(words);mapping={c:chr(0xe000+i) for i,c in enumerate(sorted(set(''.join(words))))}
  for transformed in ([w[::-1] for w in words],[''.join(sorted(w)) for w in words],[''.join(mapping[c] for c in w) for w in words]):
   f=feature(transformed)
   for part in ['partition','rank_counts','characters']:assert f[part]==original[part]
  invariance.append(dict(view=view,key=key,words=len(words),reversed=True,sorted=True,bijective=True))
assert saved==dict(candidates=fits,queries=queries) and invariance==inv
panels={'PRIMARY':['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'],'FINAL_FOLDED':['AR_LETTERS','EN_LETTERS','HE_FOLDED','LA_EXPANDED'],'ABJAD':['AR_LETTERS','EN_ABJAD','HE_FOLDED','LA_ABJAD'],'LITERAL':['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_LITERAL']};languages=['Arabic','English','Hebrew','Latin'];families=['PARTITION','FREQUENCY','COMBINED'];distance_checks=0

def support(f,role,family):
 n=f['partition'];part=min(n['length_counts'].get(str(i),0) for i in range(2,7))>=(5 if role=='query' else 50);freq=n['tokens']==(500 if role=='query' else 10000) and f['characters']>0 and f['nonempty_letter_words'];return part if family=='PARTITION' else freq if family=='FREQUENCY' else part and freq

def infer(q,candidates,family):
 global distance_checks
 if not support(q,'query',family) or not all(support(c,'candidate',family) for c in candidates.values()):return dict(scorable=False,distances={},nearest=[],prediction=None,minimum=None)
 ds={}
 for label,c in candidates.items():
  shared=sum((min(F(a,q['characters']),F(b,c['characters'])) for a,b in zip(q['rank_counts'],c['rank_counts'])),F(0));freq=1-shared;part=F(0)
  if family!='FREQUENCY':
   for n in map(str,range(2,7)):
    a,b=q['partition']['histograms'][n],c['partition']['histograms'][n];part+=(1-sum((min(F(a[k],sum(a.values())),F(b[k],sum(b.values()))) for k in set(a)&set(b)),F(0)))/5
  ds[label]=part if family=='PARTITION' else freq if family=='FREQUENCY' else (part+freq)/2;distance_checks+=1
 low=min(ds.values());winners=sorted(k for k,v in ds.items() if v==low);return dict(scorable=True,distances={k:str(v) for k,v in ds.items()},nearest=winners,prediction=winners[0] if len(winners)==1 else None,minimum=str(low))
def calibration(rows):
 assert len(rows)==16
 if not all(r['closed']['scorable'] and r['absent']['scorable'] for r in rows):return dict(pass_gate=False,reason='support_or_count_failure',threshold=None)
 if not all(r['closed']['prediction']==r['truth'] for r in rows):return dict(pass_gate=False,reason='closed_rank_failure',threshold=None)
 high=max(F(r['closed']['minimum']) for r in rows);low=min(F(r['absent']['minimum']) for r in rows);ok=high<low
 return dict(pass_gate=ok,reason='strict_calibration_separation' if ok else 'no_strict_distance_separation',threshold=str((high+low)/2) if ok else None,max_known=str(high),min_absent=str(low))
def summary(rows,cal):
 t=F(cal['threshold']) if cal['threshold'] is not None else None
 def accepted(r):return t is not None and r['prediction'] is not None and F(r['minimum'])<=t
 n=len(rows);coverage=sum(r['closed']['scorable'] for r in rows);correct=sum(r['closed']['prediction']==r['truth'] for r in rows);ac=sum(accepted(r['closed']) and r['closed']['prediction']==r['truth'] for r in rows);aw=sum(accepted(r['closed']) and r['closed']['prediction']!=r['truth'] for r in rows);fa=sum(accepted(r['absent']) for r in rows);conf=Counter((r['truth'],r['closed']['prediction'] or ('unscorable' if not r['closed']['scorable'] else 'tie')) for r in rows)
 return dict(queries=n,scorable=coverage,unique_correct=correct,accepted_correct=ac,accepted_wrong=aw,unaccepted=n-ac-aw,absent_false_accepts=fa,confusion=[dict(truth=a,predicted=b,count=c) for (a,b),c in sorted(conf.items())],pass_gate=cal['pass_gate'] and n==32 and coverage==32 and ac==32 and aw==0 and fa==0)
for panel,vs in panels.items():
 assigned=dict(zip(languages,vs));candidates={l:fits[v] for l,v in assigned.items()}
 for family in families:
  key=panel+'|'+family;p=results['configurations'][key];rows=[]
  for qid,q in sorted(queries.items()):
   if q['view']==assigned[q['truth']]:rows.append(dict(query_id=qid,truth=q['truth'],book=q['book'],role=q['role'],block=q['block'],closed=infer(q['feature'],candidates,family),absent=infer(q['feature'],{k:v for k,v in candidates.items() if k!=q['truth']},family)))
  assert p['panel']==panel and p['family']==family and p['rows']==rows;calrows=[r for r in rows if r['role']=='calibration'];ev=[r for r in rows if r['role']=='evaluation'];cal=calibration(calrows);assert p['calibration']==cal and p['calibration_summary']==summary(calrows,cal) and p['evaluation_summary']==summary(ev,cal);assert p['by_language']=={l:summary([r for r in ev if r['truth']==l],cal) for l in languages};assert p['by_book']=={b:summary([r for r in ev if r['book']==b],cal) for b in ['NUM','DEU']}
common=[]
for panel in panels:
 for role in ['calibration','evaluation']:
  arrays={f:{r['query_id']:r for r in results['configurations'][panel+'|'+f]['rows'] if r['role']==role} for f in families};keys=sorted(k for k in arrays['PARTITION'] if all(arrays[f][k]['closed']['scorable'] for f in families));common.append(dict(panel=panel,role=role,query_ids=keys,scorable=len(keys),correct={f:sum(arrays[f][k]['closed']['prediction']==arrays[f][k]['truth'] for k in keys) for f in families}))
assert common==results['common_support'] and results['native_text_accessed'] is False and results['adaptive_within_book_followup'] is True
stream=io.StringIO();suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(n) for n in ['tests.test_rank_frequency_benchmark','tests.test_multiplicity_benchmark']]);test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(ROOT/'results/E057/v1/test_output.txt').write_text(stream.getvalue(),encoding='utf-8');assert test.wasSuccessful();v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),selected_token_checks=selected_checks,word_feature_checks=word_checks,feature_sets=len(fits)+len(queries),exact_distance_checks=distance_checks,configuration_query_checks=576,tests=test.testsRun,verifier_sha256=sha('tools/verify_rank_frequency_benchmark.py'),native_text_accessed=False);dump(ROOT/'results/E057/v1/validation.json',v);print(v)
