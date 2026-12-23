from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,subprocess,json,itertools
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E150/v1');r=load('data/metadata/E150_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_frozen_decoder_audit','tests.test_ctc_prefix_beam','tests.test_ctc_numpy'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 28 tests' in x.stderr
# Independent forward-only state graph with gathered predecessor lists.
def graph_probability(logits,target):
 T,C=logits.shape
 if T==0:return 0. if not target else -np.inf
 top=logits.max(axis=1,keepdims=True);lp=logits-top-np.log(np.exp(logits-top).sum(axis=1,keepdims=True));states=[0]
 for k in target:states.extend([k,0])
 S=len(states);pred=np.zeros((S,3),dtype=int);allowed=np.zeros((S,3),dtype=bool)
 for s in range(S):
  choices=[s]
  if s>0:choices.append(s-1)
  if s>1 and states[s]!=0 and states[s]!=states[s-2]:choices.append(s-2)
  for j,q in enumerate(choices):pred[s,j]=q;allowed[s,j]=True
 alpha=np.full(S,-np.inf);alpha[0]=lp[0,0]
 if S>1:alpha[1]=lp[0,states[1]]
 for t in range(1,T):
  gathered=alpha[pred];gathered[~allowed]=-np.inf;alpha=lp[t,states]+np.logaddexp.reduce(gathered,axis=1)
 return float(alpha[-1] if S==1 else np.logaddexp(alpha[-1],alpha[-2]))
for c in load('results/E149/v1/exhaustive_cases.json'):
 logits=np.random.default_rng(14900+100*c['C']+c['T']).normal(0,1,(c['T'],c['C']))
 for h in c['exact']:assert abs(graph_probability(logits,h['labels'])-h['log_probability'])<1e-10
for c in load('results/E149/v1/extreme_cases.json'):
 logits=c['scale']*np.array([[1,-1,.5],[-1,1,-.5],[1,-1,.5],[-1,1,-.5]],float)
 for h in c['result']['hypotheses']:assert abs(graph_probability(logits,h['labels'])-h['stored_log_probability'])<1e-8
features=np.load('results/E145/v1/features.npz');weights=np.load('results/E145/v1/checkpoints/epoch_060.npz');alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];labelmap={n:k for k,n in enumerate(alphabet) if n is not None};rows={z['index']:z for z in load('results/E143/v1/line_contract.json') if z['eligibility']['eligible']};outputs=[json.loads(line) for line in (O/'outputs.jsonl').read_text(encoding='utf-8').splitlines()];assert len(outputs)==321;expected=[]
for B in (1,8,32):
 for arm,view in [('paired','actual'),('mispaired','actual'),('paired','blank')]:
  for i,row in rows.items():
   if view=='blank' and row['role']!='development':continue
   expected.append((B,arm,view,i))
assert [(z['beam_size'],z['arm'],z['view'],z['index']) for z in outputs]==expected

def distance(a,b):
 prev=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  cur=[i]
  for j,y in enumerate(b,1):cur.append(min(prev[j]+1,cur[-1]+1,prev[j-1]+(x!=y)))
  prev=cur
 return prev[-1]
cache={};hypotheses=0;branch=0
for out in outputs:
 i=out['index'];row=rows[i];X=features[f'line_{i:03d}'].copy()
 if out['view']=='blank':X[:,:-1]=0
 logits=X@weights[out['arm']+'_W'];target=[labelmap[n] for n in row['eligibility']['codepoints']];path=np.argmax(logits,axis=1).tolist();greedy=[k for k,g in itertools.groupby(path) if k!=0];result=out['result'];assert greedy==out['greedy_labels'] and row['eligibility']['codepoints']==out['target_codepoints'] and out['predicted_codepoints']==[alphabet[k] for k in result['labels']] and out['decoded_length']==len(result['labels']) and out['edit_errors']==distance(target,result['labels']) and out['greedy_edit_errors']==distance(target,greedy)
 def probability(seq):
  key=(out['arm'],out['view'],i,tuple(seq))
  if key not in cache:cache[key]=graph_probability(logits,seq)
  return cache[key]
 exact=probability(result['labels']);g=probability(greedy);t=probability(target);assert abs(out['exact_selected_log_probability']-exact)<1e-8 and abs(out['exact_greedy_log_probability']-g)<1e-8 and abs(out['exact_target_log_probability']-t)<1e-8 and abs(out['selected_minus_greedy_log_probability']-(exact-g))<1e-8
 for h in result['hypotheses']:assert h['stored_log_probability']<=probability(h['labels'])+1e-8;hypotheses+=1
 assert result['labels']==result['hypotheses'][0]['labels'] and result['stored_log_probability']==result['hypotheses'][0]['stored_log_probability'] and result['beam_size']==out['beam_size'] and len(result['hypotheses'])<=out['beam_size'] and result['retained_log_mass']<=1e-8;branch+=len(X)*out['beam_size']*29
metrics=load(O/'metrics.json');assert len(metrics)==15
for m in metrics:
 subset=[z for z in outputs if (z['beam_size'],z['arm'],z['view'],z['role'])==(m['beam_size'],m['arm'],m['view'],m['role'])];total=sum(z['target_length'] for z in subset);errors=sum(z['edit_errors'] for z in subset);assert m['lines']==len(subset) and m['target_codepoints']==total and m['edit_errors']==errors and m['CER']==errors/total and m['decoded_codepoints']==sum(z['decoded_length'] for z in subset) and m['exact_lines']==sum(z['edit_errors']==0 for z in subset) and m['rows_with_exact_probability_gain']==sum(z['selected_minus_greedy_log_probability']>1e-10 for z in subset)
s=load(O/'summary.json');paired=next(m for m in metrics if (m['beam_size'],m['arm'],m['view'],m['role'])==(32,'paired','actual','development'));assert s['paired_development_beam32']==paired and s['full_budget_completed'] and s['outputs']==321 and s['probability_prediction_pass']==(paired['rows_with_exact_probability_gain']>0) and s['error_and_length_prediction_pass']==(paired['edit_errors']<329 and paired['decoded_codepoints']>47) and s['joint_diagnostic_prediction_pass']==(s['probability_prediction_pass'] and s['error_and_length_prediction_pass']);pf=load(O/'preflight.json');assert pf['branch_work']==branch and pf['cap_pass'] and branch<=r['branch_cap'];assert r['frozen_utc']<load(O/'execution_start.json')['created_utc']<load(O/'execution.json')['created_utc'] and load(O/'execution.json')['seconds']<600 and not s['previous_frozen_readiness_claims_changed'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=28,outputs_and_metrics_recomputed=321,metric_aggregates=15,independent_forward_graph_probability_checks=len(cache),pruned_hypothesis_bounds_checked=hypotheses,exact_core_known_answer_rechecks=44,branch_work=branch,prior_unique_hash_checks=len(prior),model_fitted=False,new_native_data=False,exploratory=True));print(load(O/'validation.json'))
