"""Independent count/forward-length algebra, no decoder/reference helper import."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import log,isfinite
import sys,time,ast
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha,prior_checks
from tools.E295_control_spec import SOURCES,ALPHA
from tools.E295_forward_reference import evidence
from tools.research_checkpoint_helpers import check_guard

def independent_lengths(wc,B):
 A=sorted({c for w in wc for c in w});N=len(A);cts=defaultdict(Counter)
 for w,n in wc.items():
  ctx=(None,None)
  for c in (*w,None):cts[ctx][c]+=n;ctx=ctx[1],c
 def probabilities(ctx):
  row=cts.get(ctx,{});den=sum(row.values())+F(N+1,10);out=np.array([float((row.get(c,0)+F(1,10))/den) for c in A+[None]])
  assert min(out)>0 and abs(out.sum()-1)<=1e-12;return out
 initial=probabilities((None,None));first=np.array([probabilities((None,c)) for c in A]);core=np.empty((N,N,N+1))
 for i,a in enumerate(A):
  for j,b in enumerate(A):core[i,j]=probabilities((a,b))
 dist=initial[:-1];L={0:float(initial[-1])};survive={}
 for k in range(1,B+1):
  L[k]=float(np.dot(dist,first[:,-1])) if k==1 else float(np.sum(dist*core[:,:,-1]));survive[k]=float(np.sum(dist))
  if k<B:dist=dist[:,None]*first[:,:-1] if k==1 else np.sum(dist[:,:,None]*core[:,:,:-1],axis=0)
 return dict(alphabet=A,length_probabilities=L,surviving_prefix_mass=survive,one_character_word_probabilities={c:float(initial[i]*first[i,-1]) for i,c in enumerate(A)},required_contexts=1+N+N*N,source_counts={ctx:dict(row) for ctx,row in cts.items()},source_events=sum(sum(row.values()) for row in cts.values()))
def analytical(src,units,obs):
 if not obs:return dict(evidence=src['length_probabilities'][0],length_posterior={0:1.},chosen_background=(0.,)*(8*len(units)),chosen_literals=0.,context_counts={})
 terms={n:p*.001/(1+len(units)*n*.001) for n,p in src['length_probabilities'].items() if n>0};literal=src['one_character_word_probabilities'].get(obs,0.)/(1+len(units)*.001);z=sum(terms.values())+literal;bg=[0.]*(8*len(units));length={}
 for n,v in terms.items():bg[units.index(obs)*8+n-1]=v/z;length[n]=(v+(literal if n==1 else 0.))/z
 return dict(evidence=z,length_posterior=length,chosen_background=tuple(bg),chosen_literals=literal/z,context_counts={(n,()):v for n,v in length.items()})
def check_vector(a,ref,tol):
 assert abs(a['chosen_literals']-ref['chosen_literals'])<=tol
 for x,y in zip(a['chosen_background'],ref['chosen_background']):assert abs(x-y)<=tol
 assert len(a['chosen_background'])==len(ref['chosen_background']);lens={int(k):v for k,v in a['length_posterior'].items()};ctx={ast.literal_eval(k):v for k,v in a['context_counts'].items()};assert lens.keys()==ref['length_posterior'].keys() and ctx.keys()==ref['context_counts'].keys()
 for n,v in lens.items():assert abs(v-ref['length_posterior'][n])<=tol
 for k,v in ctx.items():assert abs(v-ref['context_counts'][k])<=tol

T=time.perf_counter();R=Path('results/E306/v1');reg=load('data/metadata/E306_preregistration.json');audit=load('data/metadata/E306_audit_registration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h,p
assert check_guard('E306_one_marker_open_resource_v1')['worker_returncode']==0
assert load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E306_preregistration.json');assert np.__version__==reg['numpy_version'];tiny=readgz(R/'tiny_reference_qualification.jsonl.gz');assert len(tiny)==4;terms=0
for r,(si,raw) in zip(tiny,((s,o) for s in range(2) for o in ('x','a'))):
 assert (r['source_index'],r['observation'])==(si,raw);exact=evidence(raw,SOURCES[si],ALPHA,dict(units=('x','a'),bound=8,rules=(),weights=(),background=F(1,1000)));terms+=exact['word_checks'];sr=r['reference'];p=exact['evidence'];err=abs(log(sr['evidence'])-(log(p.numerator)-log(p.denominator)));assert err==r['absolute_log_error'] and err<=1e-10
 target=dict(evidence=float(p),length_posterior={n:float(v) for n,v in exact['length_posterior'].items()},chosen_background=tuple(float(v) for v in exact['chosen_background']),chosen_literals=float(exact['chosen_literals']),context_counts={k:float(v) for k,v in exact['context_counts'].items()});check_vector(sr,target,1e-10);assert r['exact_original_terms']==exact['word_checks']
assert terms==2044
inp=load('data/metadata/E301_study_input.json');raw=inp['queries'][1]['raw'];units=tuple(inp['units']);assert len(raw)==1;src=independent_lengths(inp['word_counts'],8);A=len(src['alphabet']);assert A==130;references=readgz(R/'historical_forward_references.jsonl.gz');assert [r['observation'] for r in references]==['',raw]
snapshot=inp['source_snapshot'];assert src['alphabet']==snapshot['alphabet'] and src['source_events']==snapshot['total_training_events'] and src['source_counts']=={tuple(r['context']):{e['token']:e['count'] for e in r['counts']} for r in snapshot['contexts']};assert F(*snapshot['alpha'])==F(1,10) and F(*snapshot['EOS_lower_bound'])==F(1,10)/(src['source_events']+F(A+1,10));assert snapshot==readgz('results/E269/v1/canonical_source_models.jsonl.gz')[0]['source']
for r in references:
 saved=r['reference']['source_forward'];assert saved['alphabet']==src['alphabet'] and saved['required_contexts']==src['required_contexts'] and saved['all_complete_rows_validated']
 for key in ('length_probabilities','surviving_prefix_mass'):
  assert {int(k) for k in saved[key]}==src[key].keys()
  for k,v in src[key].items():assert abs(saved[key][str(k)]-v)<=1e-12
 for c,v in src['one_character_word_probabilities'].items():assert abs(saved['one_character_word_probabilities'][c]-v)<=1e-12
 target=analytical(src,units,r['observation']);assert abs(saved['length_probabilities']['0']-src['length_probabilities'][0])<=1e-12;assert abs(r['reference']['evidence']-target['evidence'])<=1e-12;check_vector(r['reference'],target,1e-10)
records=readgz(R/'case_records.jsonl.gz');assert records==readgz(R/'case_progress.jsonl.gz') and len(records)==4;checks=0;actions=1+A+7*A*A;growth=A+7*A*A
for r,(i,obs,m) in zip(records,((i,o,m) for i,(o,m) in enumerate((('',False),(raw,False),('',True),(raw,True))))):
 assert (r['index'],r['observation'],r['moments'])==(i,obs,m)
 if r['status']!='COMPLETE':
  assert r['status'] in ('TIME_LIMIT','MEMORY_LIMIT','RESOURCE_LIMIT','NUMERICAL_FAILURE') and 'analysis' not in r and r['incomplete_not_zero']
  if r['status']=='TIME_LIMIT':assert r['limit_snapshot']['seconds']>180
  if r['status']=='MEMORY_LIMIT':assert r['limit_snapshot']['memory']['working_set_bytes']>512*2**20
  continue
 a=r['analysis'];target=analytical(src,units,obs);assert a['supported'] and a['complete'] and a['arithmetic']=='BINARY64_LOG_APPROXIMATE_NOT_EXACT' and a['no_state_or_path_pruning'] and a['no_word_mode'] and isfinite(a['log_evidence']) and abs(a['log_evidence']-log(target['evidence']))<=1e-8 and r['seconds']<=180 and r['memory']['working_set_bytes']<=512*2**20
 assert (a['action_states'],a['growth_states'])==((actions,growth) if obs else (1,0));assert abs(sum(a['length_posterior'].values())-1)<=1e-9
 for n,v in target['length_posterior'].items():assert abs(a['length_posterior'][str(n)]-v)<=1e-8
 if m:
  check_vector(a,target,1e-8);ctx={ast.literal_eval(k):v for k,v in a['context_counts'].items()};assert abs(sum(a['chosen_background'])+a['chosen_literals']-sum(ctx.values()))<=1e-9;assert abs(a['chosen_literals']+sum((j%8+1)*v for j,v in enumerate(a['chosen_background']))-sum(int(n)*v for n,v in a['length_posterior'].items()))<=1e-9
 checks+=1
s=load(R/'summary.json');pred=dict(all_four_tiny_forward_references_pass_2044_terms=True,all_four_historical_cases_complete_positive=all(r['status']=='COMPLETE' for r in records),both_nonempty_state_predictions_and_full_reference_outputs_pass=all(r['status']=='COMPLETE' for r in records if r['observation']),worker_900seconds_peak1GiB_and_incomplete_not_zero=s['seconds']<=900 and s['memory']['peak_working_set_bytes']<2**30);assert s['predictions']==pred and s['joint_resource_pass']==all(pred.values()) and s['complete']==checks and s['limited']==4-checks and s['predicted_nonempty_action_states']==actions and s['predicted_nonempty_growth_states']==growth
numerical=time.perf_counter()-T;assert numerical<=900;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_resource_pass=all(pred.values()),tiny_reference_cases=4,exact_original_terms=2044,historical_complete_forward_mass_references=2,completed_reverse_cases_checked=checks,nonempty_action_states_predicted=actions,nonempty_growth_states_predicted=growth,no_reverse_or_source_or_forward_reference_producer_import=True,binary64_reference_approximate_not_certified_global_error=True,prior_unique_hash_checks=len(prior),numerical_seconds=numerical,total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
