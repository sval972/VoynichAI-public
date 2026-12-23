"""Independent E103 window, fold and integer-rational prediction reconstruction."""
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
import sys,hashlib,json,random
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_matched_prediction import inspect_fit,check_summary
from tools.verify_window_benchmark import rng,digest
OUT=root/'results/E103/v1';reg=load('data/metadata/E103_preregistration.json');freeze=load(OUT/'frozen.json')
for p,h in {**reg['input_hashes'],reg['protocol']:reg['sha256'],**freeze['hashes']}.items():assert sha(p)==h
predictions=0;fits=0;summary={}
for lang in ['LA','EN']:
 out=OUT/lang;start=load(out/'started.json');assert reg['frozen_utc']<freeze['created_utc']<start['created_utc'];assert start['freeze_sha256']==sha(OUT/'frozen.json')
 for p,h in load(out/'completed.json')['hashes'].items():assert sha(p)==h
 pp=readgz(f'results/E087/v1/{lang}/paragraph_spans.jsonl.gz');pool=[];runs=[];cnt=Counter();groups=Counter();usage={r['id']:r for r in readgz('results/E087/v1/paragraph_usage.jsonl.gz') if r['language']==lang}
 for p in pp:
  assert p['usage']=='fit' and usage[p['paragraph_id']]['usage']=='fit' and usage[p['paragraph_id']]['group']==p['group'];cnt['paragraphs']+=1;gid=lang+'|'+p['group'];words=[s for s in p['spans'] if s['kind']=='word'];cnt['word_spans']+=len(words);cnt['ineligible_breaks']+=sum(not s['eligible'] for s in words);cnt['eligible_words']+=sum(s['eligible'] for s in words);cnt['hyphen_adjacent_eligible_words']+=sum(s['eligible'] and s['hyphen_adjacent'] for s in words);parts=[];part=[]
  for s in words+[None]:
   if s is None or not s['eligible']:
    if part:parts.append(part);part=[]
   else:part.append(s)
  for ri,part in enumerate(parts):
   sid=p['paragraph_id']+'|run'+str(ri);cnt['runs']+=1;cnt['discarded_tail_words']+=len(part)%4;runs.append(dict(segment_id=sid,group_id=gid,paragraph_id=p['paragraph_id'],words=len(part),tail=len(part)%4))
   for i in range(len(part)//4):
    q=part[4*i:4*i+4];pool.append(dict(segment_id=sid,group_id=gid,start=4*i,content=[s['target'] for s in q],token_ids=[s['token_id'] for s in q]));groups[gid]+=1
 cnt['windows']=len(pool);cnt['used_words']=len(pool)*4;assert pool==readgz(out/'pool.jsonl.gz') and runs==readgz(out/'runs.jsonl.gz');inv=load(out/'inventory.json');assert cnt==inv['counts'];fp=digest(pool);assert fp==inv['fingerprint'];allowed={lang+'|'+r['group'] for r in load('results/E087/v1/groups.json') if r['language']==lang and r['usage']=='fit'};assert inv['group_windows']=={g:groups.get(g,0) for g in sorted(allowed)}
 order=sorted(groups,key=lambda g:hashlib.sha256(('E017-historical-fold-v1|'+g).encode()).digest());folds={g:i%5 for i,g in enumerate(order)};assert folds==load(out/'folds.json');support=[];expected_draws=[]
 for f in range(5):
  fit=[i for i,w in enumerate(pool) if folds[w['group_id']]!=f];ev=[i for i,w in enumerate(pool) if folds[w['group_id']]==f];fg={pool[i]['group_id'] for i in fit};eg={pool[i]['group_id'] for i in ev};assert not fg&eg;support.append(dict(fold=f,fitting_windows=len(fit),evaluation_windows=len(ev),fitting_groups=len(fg),evaluation_groups=len(eg),pass_=len(fit)>=512 and len(ev)>=64 and len(fg)>=4 and len(eg)>=2));support[-1]['pass']=support[-1].pop('pass_')
  for rep in range(16):
   selected=rng('E017-fit-v1',fp,f,rep).sample(fit,512);test=sorted(rng('E017-eval-v1',fp,f,rep).sample(ev,64));expected_draws.append(dict(fold=f,repetition=rep,fitting_128=sorted(selected[:128]),fitting_512=sorted(selected),evaluation=test))
 assert load(out/'support.json')==dict(pass_=True,folds=support) if False else all(r['pass'] for r in support)
 assert load(out/'support.json')=={'pass':True,'folds':support};assert expected_draws==readgz(out/'draws.jsonl.gz');models=readgz(out/'models.jsonl.gz');pred=readgz(out/'predictions.jsonl.gz');scores=readgz(out/'scores.jsonl.gz');assert len(models)==len(pred)==len(scores)==160;idx=0
 def words(ii):return [[list(w) for w in pool[i]['content']] for i in ii]
 for d in expected_draws:
  for budget in [128,512]:
   key=dict(fold=d['fold'],repetition=d['repetition'],budget=budget)
   for row in [models[idx],pred[idx],scores[idx]]:assert all(row[k]==v for k,v in key.items())
   predictions+=inspect_fit(words(d[f'fitting_{budget}']),words(d['evaluation']),models[idx],pred[idx],scores[idx]);fits+=1;idx+=1
 result=load(out/'results.json');check_summary(scores,result['summary']);summary[lang]=result['summary'];dump(out/'verification.json',dict(status='pass',verifier_sha256=sha(__file__),fits=160,boundary_predictions=30720));print(lang,'verified',flush=True)
old=load('results/E017/v1/results.json')['configurations'];contrasts=[]
for config,info in old.items():
 if config.startswith('CW|'):continue
 for lang in ['LA','EN']:
  for budget in ['128','512']:
   a=info['summary'][budget]['gains']['CTX_minus_EDGE']['mean'];b=summary[lang][budget]['gains']['CTX_minus_EDGE']['mean'];contrasts.append(dict(native_config=config,source=lang,budget=int(budget),native_mean=a,source_mean=b,difference=a-b,scope='Difference of source means; not paired groups'))
assert len(contrasts)==48;dump(OUT/'summary.json',summary);dump(OUT/'contrasts.json',contrasts)
import re
nt=int(re.search(r'Ran (\d+) tests',(OUT/'tests.txt').read_text()).group(1));prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),prior_unique_hash_checks=len(prior),fits=fits,boundary_predictions=predictions,model_probabilities=3*predictions,contrasts=len(contrasts),tests=nt,main_holdout_used=False));print(load(OUT/'validation.json'))
