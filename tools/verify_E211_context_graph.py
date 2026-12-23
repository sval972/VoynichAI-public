"""Direct whole-path enumeration oracle; does not call production graph/DP."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E211/v1');r=load('data/metadata/E211_preregistration.json')
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
assert sha(r['protocol'])==r['sha256'] and not (O/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_context_reading_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 26 tests' in q.stderr
def enc(x):
 if isinstance(x,F):return [x.numerator,x.denominator]
 if isinstance(x,dict):return {k:enc(v) for k,v in x.items()}
 if isinstance(x,list):return [enc(v) for v in x]
 return x
book={'x':['a','b'],'y':['b'],'xx':['aa','b'],'xy':['ab']}
def enumerate_streams(tokens,table):
 output=[]
 def walk(token_index,offset,stream):
  if token_index==len(tokens):output.append(stream);return
  token=tokens[token_index]
  if offset==len(token):walk(token_index+1,0,stream);return
  for code,values in table.items():
   if token.startswith(code,offset):
    for text in sorted(set(values)):walk(token_index,offset+len(code),stream+text)
 walk(0,0,'');return output
def oracle(tokens,table,start,transition):
 paths=enumerate_streams(tokens,table);weighted=[]
 for stream in paths:
  weight=F(1)
  for j,c in enumerate(stream):weight*=start[c] if j==0 else transition[stream[j-1],c]
  weighted.append((stream,weight))
 total=sum((w for _,w in weighted),F(0));best=max((w for _,w in weighted),default=None)
 choices=[s for s,w in weighted if w==best];lo=min(choices,default=None);hi=max(choices,default=None)
 selected=sum((w for s,w in weighted if s==lo),F(0));grouped=defaultdict(F)
 for s,w in weighted:grouped[s]+=w
 return dict(tokens=tokens,paths=len(paths),total_weight=total,best_path_weight=best,best_paths=len(choices),best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(paths) and lo==hi,selected_plaintext=lo,selected_stream_weight=selected,selected_stream_conditional_mass=selected/total if paths else None,score_scope='artificial conditional parsing model; maximum path, not maximum aggregated plaintext'),grouped
singles=[[]]+[[''.join(s)] for n in range(1,7) for s in product('xy',repeat=n)]
small=[''.join(s) for n in range(1,4) for s in product('xy',repeat=n)]
queries=singles+[[a,b] for a in small for b in small];assert len(queries)==323
profiles=[('uniform',{'a':F(1),'b':F(1)},{(a,b):F(1) for a in 'ab' for b in 'ab'}),('a_favored',{'a':F(2),'b':F(1,2)},{('a','a'):F(3,2),('a','b'):F(1,3),('b','a'):F(2,5),('b','b'):F(5,4)}),('b_favored',{'a':F(1,2),'b':F(2)},{('a','a'):F(5,4),('a','b'):F(2,5),('b','a'):F(1,3),('b','b'):F(3,2)})]
records=load(O/'grid.json');assert len(records)==969;path_count=0;rows=[];uniform=True;positive=True
for name,start,trans in profiles:
 for i,tokens in enumerate(queries):
  z=records[len(rows)];expected,grouped=oracle(tokens,book,start,trans)
  assert z==dict(profile=name,index=i,result=enc(expected)),(name,i)
  path_count+=expected['paths'];uniform&=name!='uniform' or expected['total_weight']==expected['paths']
  positive&=not expected['paths'] or F(0)<expected['selected_stream_weight']<=expected['total_weight']
  rows.append(dict(profile=name,index=i,paths=expected['paths'],distinct_streams=len(grouped),same_stream_multiple_paths=len(grouped)<expected['paths']))
long=load(O/'long.json');assert len(long)==2
for z,n in zip(long,(100,500)):
 assert z['length']==n
 c0,c1=1,2
 for _ in range(2,n+1):c0,c1=c1,2*c1+2*c0
 f0,f1=0,1
 for _ in range(n+1):f0,f1=f1,f0+f1
 e=dict(tokens=['x'*n],paths=c1,total_weight=F(c1),best_path_weight=F(1),best_paths=c1,best_plaintext_minimum='a'*n,best_plaintext_maximum='b'*n,unique_best_plaintext=False,selected_plaintext='a'*n,selected_stream_weight=F(f0),selected_stream_conditional_mass=F(f0,c1),score_scope='artificial conditional parsing model; maximum path, not maximum aggregated plaintext')
 assert z['result']==enc(e) and c1>2**64
demo,groups=oracle(['xx'],{'x':['a'],'xx':['aa','b']},{'a':F(1),'b':F(3,2)},{(a,b):F(1) for a in 'ab' for b in 'ab'})
assert load(O/'mode_counterexample.json')==enc(demo) and demo['selected_plaintext']=='b' and groups['aa']>groups['b']
barrier,_=oracle(['x','x'],{'xx':['a']},{'a':F(1)},{('a','a'):F(1)})
predicates=dict(exhaustive969_all_fields_exact=True,uniform_total_equals_paths=bool(uniform),positive_selected_mass=bool(positive),barrier_blocks_cross_token_code=barrier['paths']==0,maximum_path_not_plaintext_mode=demo['selected_stream_conditional_mass']==F(3,7),long_recurrences_exact=True)
assert all(predicates.values())
dump(O/'oracle_cases.json',rows);dump(O/'summary.json',dict(predicates=predicates,joint_necessary_qualification=all(predicates.values()),grid_cases=969,oracle_complete_paths=path_count,long_cases=2,fixtures=26,generated_only=True,maximum_path_not_maximum_stream=True,prior_hashes_preserved=True))
prior=prior_checks();g=load('logs/storage_resume_2026_10_03/E211_context_graph_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),grid_cases=969,oracle_complete_paths=path_count,all_fields_exact=True,long_recurrences=2,fixtures=26,prior_unique_hash_checks=len(prior)))
print(load(O/'summary.json'))
