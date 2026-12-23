from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,math,itertools,subprocess,json,time
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from src.imaging.ctc_numpy import loss_gradient
from src.imaging.ctc_prefix_beam import prefix_beam
O=Path('results/E153/v1');r=load('data/metadata/E153_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_nonlinear_ctc','tests.test_ctc_numpy','tests.test_ctc_prefix_beam','tests.test_frozen_decoder_audit'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 40 tests' in x.stderr
alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];mapping={v:k for k,v in enumerate(alphabet) if v is not None};contracts=[z for z in load('results/E143/v1/line_contract.json') if z['eligibility']['eligible']];F=np.load('results/E145/v1/features.npz');rows=[dict(index=z['index'],X=F[f'line_{z["index"]:03d}'],target=[mapping[c] for c in z['eligibility']['codepoints']],legacy=z['role']) for z in contracts];assert len(rows)==42
exposure=load('data/metadata/E153_exposure.json');assert exposure['fit_indices']==[z['index'] for z in rows] and exposure['old_development_indices']==[z['index'] for z in rows if z['legacy']=='development'];manifest=load(O/'training_manifest.json');assert len(manifest)==42
for z,m,c in zip(rows,manifest,contracts):assert m['index']==z['index'] and m['new_role']=='FIT' and m['legacy_role']==z['legacy'] and m['target_codepoints']==c['eligibility']['codepoints'] and m['matched_empty_control_T']==len(z['X']) and m['feature_source_sha256']==sha('results/E145/v1/features.npz')
donors={z['index']:rows[(k+1)%42] for k,z in enumerate(rows)};pre=load(O/'preflight.json');assert pre['cyclic_donors']=={str(k):z['index'] for k,z in donors.items()} and pre['feasible'] and pre['planned_updates_per_arm']==16800 and pre['source2_image_still_unacquired']

def logits(X,P):
 h=np.tanh(np.dot(X,P['W1']));b=np.concatenate((h,np.ones((len(h),1))),axis=1);return np.dot(b,P['W2']),h,b

def distance(a,b):
 last=list(range(len(b)+1))
 for i,v in enumerate(a,1):
  cur=[i]
  for j,w in enumerate(b,1):cur.append(min(last[j]+1,cur[-1]+1,last[j-1]+(v!=w)))
  last=cur
 return last[-1]

def greedy(a):return [int(k) for k,g in itertools.groupby(a.argmax(axis=1)) if k!=0]

def graph_probability(a,target):
 T,C=a.shape;top=a.max(axis=1,keepdims=True);lp=a-top-np.log(np.exp(a-top).sum(axis=1,keepdims=True));states=[0]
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

def metric(outputs):
 n=sum(z['target_length'] for z in outputs);e=sum(z['edit_errors'] for z in outputs)
 return dict(lines=len(outputs),target_codepoints=n,decoded_codepoints=sum(z['decoded_length'] for z in outputs),edit_errors=e,CER=e/n if n else None,exact_lines=sum(z['edit_errors']==0 for z in outputs),nonempty_outputs=sum(z['decoded_length']>0 for z in outputs),CTC_loss_per_target=sum(z['reference_CTC_loss'] for z in outputs)/n if n else None)

def near(a,b):
 assert set(a)==set(b)
 for k,v in a.items():
  if isinstance(v,float):assert math.isclose(v,b[k],rel_tol=1e-9,abs_tol=1e-8),(k,v,b[k])
  else:assert v==b[k],(k,v,b[k])

rng=np.random.default_rng(20261002);initial={'W1':rng.normal(0,1/math.sqrt(40),(41,64)),'W2':rng.normal(0,1/math.sqrt(64),(65,30))};initial['W1'][-1]=0;initial['W2'][-1]=0;params={a:{k:v.copy() for k,v in initial.items()} for a in ('paired','mispaired')};mom={a:{k:np.zeros_like(v) for k,v in initial.items()} for a in params};vel={a:{k:np.zeros_like(v) for k,v in initial.items()} for a in params};steps={a:0 for a in params};cps=load(O/'checkpoint_manifest.json');epochs=load(O/'training_epochs.json');checked=0

def checkpoint(epoch):
 global checked
 rec=next(z for z in cps if z['epoch']==epoch);assert sha(rec['path'])==rec['sha256'];arrays=np.load(rec['path'])
 for arm in params:
  assert int(arrays[arm+'_steps'])==steps[arm]==rec['steps_per_arm']
  for k in initial:
   for prefix,source in [('',params),('_m',mom),('_v',vel)]:assert np.allclose(arrays[arm+prefix+'_'+k],source[arm][k],rtol=1e-10,atol=1e-10),(epoch,arm,k,prefix)
 checked+=1
checkpoint(0)
initial_outputs=load(O/'initial_outputs.json');assert len(initial_outputs)==84
for out in initial_outputs:
 z=next(z for z in rows if z['index']==out['index']);a=logits(z['X'],initial)[0];pred=greedy(a);assert out['predicted_codepoints']==[alphabet[k] for k in pred] and out['edit_errors']==distance(z['target'],pred);assert abs(out['reference_CTC_loss']+graph_probability(a,z['target']))<1e-8 and abs(out['exact_selected_log_probability']-graph_probability(a,pred))<1e-8
for arm,m in load(O/'initial_metrics.json').items():near(m,metric([z for z in initial_outputs if z['arm']==arm]))
start=time.perf_counter()
for rec in epochs:
 epoch=rec['epoch'];order=np.random.default_rng(20261002+epoch).permutation(42);assert rec['source_order']==[rows[int(k)]['index'] for k in order];objectives={a:{'real':[],'empty':[]} for a in params};norms={a:[] for a in params}
 for k in order:
  z=rows[int(k)]
  for kind in ('real','empty'):
   X=z['X'].copy()
   if kind=='empty':X[:,:-1]=0
   for arm,P in params.items():
    target=(z['target'] if arm=='paired' else donors[z['index']]['target']) if kind=='real' else [];a,h,b=logits(X,P);loss,g=loss_gradient(a,target);normalizer=len(target) if target else len(X);g=g/normalizer;grad={'W1':np.dot(X.T,np.dot(g,P['W2'][:-1].T)*(1-h*h)),'W2':np.dot(b.T,g)};norm=math.sqrt(sum(float(np.sum(v*v)) for v in grad.values()));objectives[arm][kind].append(loss/normalizer);norms[arm].append(norm)
    if norm>5:grad={name:v*(5/norm) for name,v in grad.items()}
    steps[arm]+=1;t=steps[arm]
    for name,G in grad.items():
     mom[arm][name]=.9*mom[arm][name]+.1*G;vel[arm][name]=.999*vel[arm][name]+.001*G*G;P[name]-=.01*(mom[arm][name]/(1-.9**t))/(np.sqrt(vel[arm][name]/(1-.999**t))+1e-8)
 assert rec['steps_per_arm']==steps['paired']==steps['mispaired']==84*epoch
 for arm in params:
  near(rec['online_preupdate_objective_mean'][arm],{kind:float(np.mean(v)) for kind,v in objectives[arm].items()});assert abs(rec['max_preclip_gradient_norm'][arm]-max(norms[arm]))<1e-8
 if 'original_fit_greedy_metrics' in rec:
  for arm,P in params.items():
   outputs=[]
   for z in rows:
    a=logits(z['X'],P)[0];pred=greedy(a);outputs.append(dict(target_length=len(z['target']),decoded_length=len(pred),edit_errors=distance(z['target'],pred),reference_CTC_loss=-graph_probability(a,z['target'])))
   near(rec['original_fit_greedy_metrics'][arm],metric(outputs))
 if epoch in [c['epoch'] for c in cps]:checkpoint(epoch);print(dict(replayed_epoch=epoch,seconds=round(time.perf_counter()-start,2)),flush=True)
assert [z['epoch'] for z in epochs]==list(range(1,len(epochs)+1))
freeze=load(O/'final_model_freeze.json');assert freeze['completed_epochs']==len(epochs) and freeze['model_path']==cps[-1]['path'] and sha(freeze['model_path'])==freeze['model_sha256'] and freeze['weight_updates_finished'] and freeze['source2_image_not_acquired'];assert exposure['frozen_utc']<cps[0]['created_utc']<freeze['created_utc'];assert r['frozen_utc']<cps[0]['created_utc']
outputs=[json.loads(s) for s in (O/'final_outputs.jsonl').read_text(encoding='utf-8').splitlines()];expected=[(arm,mode,index) for arm in params for mode in ('greedy','beam32') for index in [z['index'] for z in rows]+['blank_T040','blank_T080','blank_T160','blank_T320']];assert [(z['arm'],z['mode'],z['index']) for z in outputs]==expected[:len(outputs)];probchecks=0;bounds=0
for out in outputs:
 if out['role']=='source1_fit':z=next(z for z in rows if z['index']==out['index']);X=z['X'];target=z['target']
 else:T=int(out['index'].split('T')[1]);X=np.zeros((T,41));X[:,-1]=1;target=[];assert out['role']=='software_blank' and T in (40,80,160,320)
 a=logits(X,params[out['arm']])[0];pred=[mapping[k] for k in out['predicted_codepoints']];assert out['target_codepoints']==[alphabet[k] for k in target] and out['target_length']==len(target) and out['decoded_length']==len(pred) and out['edit_errors']==distance(target,pred)
 assert abs(out['reference_CTC_loss']+graph_probability(a,target))<1e-8 and abs(out['exact_selected_log_probability']-graph_probability(a,pred))<1e-8;probchecks+=2
 if out['mode']=='greedy':assert pred==greedy(a) and out['beam'] is None
 else:
  result=prefix_beam(a,32);assert result['labels']==pred and result['labels']==out['beam']['labels'];assert abs(result['stored_log_probability']-out['beam']['stored_log_probability'])<1e-8
  for h in out['beam']['hypotheses']:assert h['stored_log_probability']<=graph_probability(a,h['labels'])+1e-8;bounds+=1
metrics=load(O/'metrics.json')
for m in metrics:near({k:v for k,v in m.items() if k not in ('arm','role','mode')},metric([z for z in outputs if (z['arm'],z['role'],z['mode'])==(m['arm'],m['role'],m['mode'])]))
s=load(O/'summary.json');pair=next(m for m in metrics if (m['arm'],m['mode'],m['role'])==('paired','beam32','source1_fit'));wrong=next(m for m in metrics if (m['arm'],m['mode'],m['role'])==('mispaired','beam32','source1_fit'));nulls=[m for m in metrics if m['arm']=='paired' and m['role']=='software_blank'];full=len(epochs)==200 and len(outputs)==184;fit=full and pair['CER']<=.5 and pair['edit_errors']<wrong['edit_errors'];null=full and len(nulls)==2 and all(m['lines']==4 and m['nonempty_outputs']==0 for m in nulls);assert s['full_budget_completed']==full and s['source_fit_prediction_pass']==fit and s['empty_refusal_prediction_pass']==null and s['primary_engineering_prediction_pass']==(fit and null) and s['updates_per_arm']==84*len(epochs);prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=40,independently_replayed_updates=2*84*len(epochs),checkpoint_arrays_verified=checked,epoch_objectives_and_orders_verified=len(epochs),initial_outputs_verified=84,final_outputs_verified=len(outputs),metric_aggregates=len(metrics),independent_forward_graph_probabilities=probchecks,pruned_hypothesis_bounds_checked=bounds,prior_unique_hash_checks=len(prior),source2_pixels_used=False,new_native_data=False,replay_seconds=time.perf_counter()-start));print(load(O/'validation.json'))
