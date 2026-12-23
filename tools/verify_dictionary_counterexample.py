"""E073 independent integer-count-vector certificates, without string permutation helper."""
import sys,itertools,io,unittest
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E073/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E073_preregistration.json');st=load(out/'started.json')
for p,h in {**reg['input_hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256'],'tools/run_dictionary_counterexample.py':st['runner_sha256'],'src/statistics/dictionary_counterexample.py':st['module_sha256']}.items():assert sha(p)==h
assert st['created_utc']>reg['frozen_utc'];observed_d=load(out/'decompositions.json');observed_n=readgz(out/'neighbors.jsonl.gz');observed_p=load(out/'paths.json');observed_e=readgz(out/'changed_occurrences.jsonl.gz');observed_k=load(out/'key_cycles.json');truths={r['view']:r for r in load('results/E071/v1/evaluation_keys.json')};expected_d=[];expected_e=[];expected_n=[];path_checks=0;vector_checks=0
for v in ['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']:
 req=load(f'results/E071/v1/request_{v}.json');a=req['alphabet'];k=len(a);truth=truths[v]['cipher_to_plain_indices'];lex=defaultdict(list)
 def vector(w):c=Counter(w);return tuple(c[ch] for ch in a)
 def bagstr(vec):return ''.join(ch*n for ch,n in zip(a,vec))
 for r in req['fit_words']:lex[vector(r['word'])].append((r['count'],r['word']))
 for vec in lex:lex[vec]=[w for n,w in sorted(lex[vec],key=lambda t:(-t[0],t[1]))]
 stages=dict(estimation=readgz(f'results/E071/v1/estimation_{v}.jsonl.gz'),evaluation1=readgz(f'results/E071/v1/evaluation_{v}.jsonl.gz'),evaluation2=readgz(f'results/E072/v1/evaluation_{v}.jsonl.gz'));hist={s:Counter(vector(r['target']) for r in rr) for s,rr in stages.items()};base={s:sum(n for vec,n in hh.items() if vec in lex) for s,hh in hist.items()}
 def mapped(vec,p):
  outvec=[0]*k
  for i,n in enumerate(vec):outvec[p[i]]+=n
  return tuple(outvec)
 def perm(key):return [key[truth.index(i)] for i in range(k)]
 def score(p):return {s:sum(n for vec,n in hh.items() if mapped(vec,p) in lex) for s,hh in hist.items()}
 for source in ['E071','E072']:
  selected=next(r for r in load(f'results/{source}/v1/selected_keys.json')['rows'] if r['view']==v);key=selected['key'];p=perm(key);cycles=[];unused=set(range(k))
  while unused:
   first=min(unused);cycle=[first];nxt=p[first]
   while nxt!=first:cycle.append(nxt);nxt=p[nxt]
   unused.difference_update(cycle)
   if len(cycle)>1:cycles.append(cycle)
  expected=dict(view=v,source=source,start=selected['start'],plain_permutation=p,cycles_indices=cycles,cycles_symbols=[[a[i] for i in c] for c in cycles]);assert expected==next(r for r in observed_k if r['view']==v and r['source']==source)
  for stage,rows in stages.items():
   count=Counter();types=defaultdict(Counter);correct=reference=0
   for r in rows:
    old=vector(r['target']);new=mapped(old,p);left=lex.get(old,[]);right=lex.get(new,[]);category=('both_' if left and right else 'neither_')+('unchanged' if old==new else 'changed') if bool(left)==bool(right) else 'gain' if right else 'loss';count[category]+=1;types[category][r['target']]+=1;pred=right[0] if right else '<UNK>';ref=left[0] if left else '<UNK>';correct+=pred==r['target'];reference+=ref==r['target'];assert old==new or pred!=r['target']
    if category in ['gain','loss','both_changed']:expected_e.append(dict(token_id=r['token_id'],target=r['target'],category=category,old_bag=bagstr(old),new_bag=bagstr(new),prediction=pred,reference_prediction=ref,view=v,source=source,stage=stage))
   truehits=count['loss']+count['both_changed']+count['both_unchanged'];hits=count['gain']+count['both_changed']+count['both_unchanged'];expected_d.append(dict(view=v,source=source,stage=stage,n=len(rows),counts=dict(sorted((c,n) for c,n in count.items() if n)),true_hits=truehits,selected_hits=hits,hit_delta=count['gain']-count['loss'],gains=count['gain'],losses=count['loss'],correct=correct,true_key_correct=reference,type_counts={c:[dict(word=w,count=n) for w,n in sorted(t.items(),key=lambda x:(-x[1],x[0]))] for c,t in sorted(types.items())}));assert hits-truehits==count['gain']-count['loss']
  pp=[r for r in observed_p if r['view']==v and r['source']==source];current=truth[:]
  for step,r in enumerate(pp):
   if step:
    i=next(i for i in range(k) if current[i]!=key[i]);j=current.index(key[i]);assert r['swap']==[i,j];current[i],current[j]=current[j],current[i]
   else:assert r['swap'] is None
   assert r['step']==step and r['key']==current and r['hits']==score(perm(current));path_checks+=1
  assert current==key
 for i,j in itertools.combinations(range(k),2):
  hits={};changed={}
  for stage,hh in hist.items():
   hit=change=0
   for vec,n in hh.items():
    vv=list(vec);vv[i],vv[j]=vv[j],vv[i];nv=tuple(vv);hit+=n*(nv in lex);change+=n*(nv!=vec);vector_checks+=1
   hits[stage]=hit;changed[stage]=change
  expected_n.append(dict(view=v,pair=[i,j],symbols=[a[i],a[j]],hits=hits,delta={s:h-base[s] for s,h in hits.items()},changed_occurrences=changed))
 print(dict(view=v,verified=True),flush=True)
assert expected_d==observed_d and expected_e==observed_e and expected_n==observed_n
summary=load(out/'summary.json');expected=[]
for v in ['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']:
 rr=[r for r in expected_n if r['view']==v];expected.append(dict(view=v,neighbors=len(rr),stages={s:dict(better=sum(r['delta'][s]>0 for r in rr),tied=sum(r['delta'][s]==0 for r in rr),worse=sum(r['delta'][s]<0 for r in rr),max_delta=max(r['delta'][s] for r in rr),structurally_unchanged=sum(r['changed_occurrences'][s]==0 for r in rr)) for s in ['estimation','evaluation1','evaluation2']}))
assert summary['neighborhoods']==expected and summary['selected']==[{k:v for k,v in r.items() if k!='type_counts'} for r in expected_d]
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_dictionary_counterexample');stream=io.StringIO();t=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue());assert t.wasSuccessful()
dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_dictionary_counterexample.py'),tests=t.testsRun,prior_unique_hash_checks=len(prior),decompositions=len(expected_d),changed_occurrences=len(expected_e),true_key_neighbors=len(expected_n),staged_neighbor_scores=len(expected_n)*3,count_vector_checks=vector_checks,path_states=path_checks,main_holdout_used=False));print(load(out/'validation.json'),flush=True)
