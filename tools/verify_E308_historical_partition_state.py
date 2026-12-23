"""Independent prefix-cylinder stopping reference and suffix-definition census."""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict,Counter
import sys,time,ast
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha,prior_checks
from tools.E307_control_spec import CASES
from tools.E295_forward_reference import evidence
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E308/v1');reg=load('data/metadata/E308_preregistration.json');audit=load('data/metadata/E308_audit_registration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h,p
assert check_guard('E308_historical_partition_state_v1')['worker_returncode']==0;assert load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E308_preregistration.json');tiny=readgz(R/'tiny_reference_records.jsonl.gz');assert len(tiny)==64;exact_terms=0
def check_moments(a,ref,tol):
 assert len(a['chosen_rules'])==len(ref['chosen_rules']) and len(a['chosen_background'])==len(ref['chosen_background'])
 for k in ('chosen_rules','chosen_background'):
  for x,y in zip(a[k],ref[k]):assert abs(x-float(y))<=tol
 assert abs(a['chosen_literals']-float(ref['chosen_literals']))<=tol;lens={int(k):v for k,v in a['length_posterior'].items()};ctx={ast.literal_eval(k):v for k,v in a['context_counts'].items()};assert lens.keys()==ref['length_posterior'].keys() and ctx.keys()==ref['context_counts'].keys()
 for k,v in ref['length_posterior'].items():assert abs(lens[k]-float(v))<=tol
 for k,v in ref['context_counts'].items():assert abs(ctx[k]-float(v))<=tol
for r,c in zip(tiny,CASES):
 assert r['index']==c['index'];ref=evidence(c['observation'],c['word_counts'],F(1,10),c['channel']);a=r['analysis'];assert a['supported']==ref['supported'] and abs(a['evidence']-float(ref['evidence']))<=1e-10;check_moments(a,ref,1e-10);exact_terms+=ref['word_checks']
assert exact_terms==462
inp=load('data/metadata/E301_study_input.json');wc=inp['word_counts'];A=tuple(inp['source_snapshot']['alphabet']);N=len(A);cols={c:i for i,c in enumerate(A)};rules=tuple(tuple(r) for r in inp['rules']);units=tuple(inp['units']);raw=inp['queries'][1]['raw'];counts=defaultdict(Counter)
for word,n in wc.items():
 seq=(None,None,*word,None)
 for i in range(2,len(seq)):counts[seq[i-2:i]][seq[i]]+=n
saved={tuple(r['context']):{v['token']:v['count'] for v in r['counts']} for r in inp['source_snapshot']['contexts']};assert {k:dict(v) for k,v in counts.items()}==saved and N==130 and len(rules)==10
def p(ctx,c):
 row=counts.get(ctx,{});return F(10*row.get(c,0)+1,10*sum(row.values())+N+1)
def row(ctx):return np.array([float(p(ctx,c)) for c in (*A,None)])
initial=row((None,None));bos=np.stack([row((None,c)) for c in A]);core=np.stack([row((a,b)) for a in A for b in A]).reshape(N,N,N+1);stop=[];regular=core[:,:,-1];first=bos[:,-1];start=float(initial[-1])
for t in range(9):
 stop.append((regular,first,start))
 if t<8:start=float(np.sum(initial[:-1]*first));first=np.sum(bos[:,:-1]*regular,axis=1);regular=np.sum(core[:,:,:-1]*regular[None,:,:],axis=2)
def S(t,ctx):
 regular,first,start=stop[t]
 if ctx==(None,None):return start
 if ctx[0] is None:return float(first[cols[ctx[1]]])
 return float(regular[cols[ctx[0]],cols[ctx[1]]])
kernels=readgz(R/'source_stopping_kernels.jsonl.gz');assert len(kernels)==9
for r,(regular,first,start) in zip(kernels,stop):assert np.max(np.abs(np.asarray(r['interior'])-regular))<=1e-12 and np.max(np.abs(np.asarray(r['after_one_BOS'])-first))<=1e-12 and abs(r['BOS']-start)<=1e-12
prefix_set={s[:k] for s,u in rules for k in range(len(s)+1)};partition=defaultdict(float)
def prefix_mass(word):
 ctx=(None,None);mass=F(1)
 for c in word:mass*=p(ctx,c);ctx=ctx[1],c
 return mass,ctx
for prefix in sorted(prefix_set,key=lambda w:(len(w),w)):
 mass,ctx=prefix_mass(prefix);depth=len(prefix);mask=tuple(i for i,(s,u) in enumerate(rules) if prefix.startswith(s))
 if depth:partition[depth,mask]+=float(mass*p(ctx,None))
 if depth==8:continue
 for char in A:
  if prefix+char in prefix_set:continue
  nextctx=ctx[1],char;pm=float(mass*p(ctx,char))
  for t in range(8-depth):partition[depth+1+t,mask]+=pm*S(t,nextctx)
savedpart=readgz(R/'historical_partitions.jsonl.gz');actual={(r['length'],tuple(r['mask'])):r['source_mass'] for r in savedpart};assert actual.keys()==partition.keys()
for k,v in partition.items():assert abs(actual[k]-v)<=1e-10
forward=readgz('results/E306/v1/historical_forward_references.jsonl.gz')[0]['reference']['source_forward']
for n in range(1,9):assert abs(sum(v for (k,m),v in partition.items() if k==n)-forward['length_probabilities'][str(n)])<=1e-10
def denominator(n,mask):return F(1)+len(units)*n*F(1,1000)+len(mask)
def word_mass(w):
 mass,ctx=prefix_mass(w);return mass*p(ctx,None)
def full_reference(obs):
 if not obs:return dict(evidence=float(p((None,None),None)),length_posterior={0:1.},chosen_rules=(0.,)*len(rules),chosen_background=(0.,)*(len(units)*8),chosen_literals=0.,context_counts={})
 bg=[0.]*(len(units)*8);cr=[0.]*len(rules);length=defaultdict(float);contexts=defaultdict(float)
 for (n,mask),mass in partition.items():
  term=mass*float(F(1,1000)/denominator(n,mask));bg[units.index(obs)*8+n-1]+=term;length[n]+=term;contexts[n,mask]+=term
 for i,(spelling,unit) in enumerate(rules):
  if unit!=obs:continue
  mask=tuple(j for j,(s,u) in enumerate(rules) if spelling.startswith(s));n=len(spelling);term=float(word_mass(spelling)/denominator(n,mask));cr[i]+=term;length[n]+=term;contexts[n,mask]+=term
 literal=0.
 if obs in cols:
  mask=tuple(j for j,(s,u) in enumerate(rules) if obs.startswith(s));literal=float(word_mass(obs)/denominator(1,mask));length[1]+=literal;contexts[1,mask]+=literal
 z=sum(length.values());return dict(evidence=z,length_posterior={n:v/z for n,v in length.items()},chosen_rules=tuple(v/z for v in cr),chosen_background=tuple(v/z for v in bg),chosen_literals=literal/z,context_counts={k:v/z for k,v in contexts.items()})
historical=readgz(R/'historical_reference_records.jsonl.gz');assert [r['observation'] for r in historical]==['',raw]
for r in historical:a=r['analysis'];ref=full_reference(r['observation']);assert a['supported'] and abs(a['evidence']-ref['evidence'])<=1e-10;check_moments(a,ref,1e-10)
table=load(R/'symbol_transition_table.json');prefixes=table['node_prefixes'];assert tuple(table['alphabet'])==A and len(set(prefixes))==len(prefixes) and set(prefixes)=={s[::-1][:k] for s,u in rules for k in range(len(s)+1)};ids={s:i for i,s in enumerate(prefixes)};trans=[]
for pref in prefixes:
 row=[]
 for c in A:row.append(ids[max((s for s in prefixes if (pref+c).endswith(s)),key=len)])
 trans.append(row)
assert trans==table['transitions'];deep=sum(len(s)>=3 for s in prefixes);current={(ids[''],())};stages=[]
for k in range(1,9):
 current={(trans[node][ci],(c,*head[:1])) for node,head in current for ci,c in enumerate(A)};savedstates=readgz(R/f'symbol_stage_{k}.jsonl.gz');assert savedstates==[dict(node=n,head=list(h)) for n,h in sorted(current)];stages.append(dict(length=k,states=len(current),lower=N if k==1 else N*N,upper=N if k==1 else N*N+deep));assert stages[-1]['lower']<=len(current)<=stages[-1]['upper']
 for node,head in current:
  if len(prefixes[node])>=3:assert tuple(reversed(prefixes[node][-2:]))==head
 shallow=defaultdict(set)
 for node,head in current:
  if len(prefixes[node])<=2:shallow[head].add(node)
 assert all(len(nodes)<=1 for nodes in shallow.values())
 if time.perf_counter()-T>900:raise RuntimeError('registered independent math cap')
census=load(R/'symbolic_census.json');growth=sum(r['states'] for r in stages);upper=N+7*(N*N+deep);assert census['stages']==stages and census['deep_nodes']==deep and census['action_states']==1+growth and census['growth_states']==growth and census['action_upper']==1+upper and census['growth_upper']==upper and upper<=118990
s=load(R/'summary.json');pred=dict(all64_tiny_reference_vectors_rechecked=True,all_historical_source_partitions_empty_marker_moments_valid=True,all_eight_symbolic_stages_and_prospective_upperbounds_valid=True,operational_300seconds_1GiB=s['seconds']<=300 and s['memory']['peak_working_set_bytes']<2**30);assert s['predictions']==pred and s['joint_resource_pass']==all(pred.values()) and s['action_states']==1+growth and s['growth_states']==growth and s['action_upper']==1+upper and s['growth_upper']==upper and s['deep_symbol_nodes']==deep and s['partition_cells']==len(partition)
numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_resource_pass=all(pred.values()),tiny_cases=64,exact_original_terms=462,historical_reference_cases=2,complete_partition_cells=len(partition),symbolic_stages=8,symbol_state_bindings=growth,symbol_nodes=len(prefixes),deep_nodes=deep,action_states=1+growth,growth_states=growth,action_upper=1+upper,growth_upper=upper,no_producer_trie_Aho_backward_or_source_probability_import=True,approximate_historical_not_certified_global_error=True,prior_unique_hash_checks=len(prior),numerical_seconds=numerical,total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
