from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,hashlib,statistics,json,subprocess,itertools
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import distance,greedy
O=Path('results/E155/v1');r=load('data/metadata/E155_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_feature_order_controls','tests.test_path_diagnosis','tests.test_nonlinear_ctc'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 28 tests' in x.stderr
alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];mapping={c:k for k,c in enumerate(alphabet) if c is not None};model=np.load(r['model_path']);rows={}
for scope,contract,fpath in [('source1_fit','results/E143/v1/line_contract.json','results/E145/v1/features.npz'),('source2_exposed_transport','results/E154/v1/line_contract.json','results/E154/v1/features.npz')]:
 F=np.load(fpath)
 for z in load(contract):
  if z['eligibility']['eligible'] if scope=='source1_fit' else z['evaluation_ready']:rows[scope,z['index']]=(F[f'line_{z["index"]:03d}'],z['eligibility']['codepoints'])
views=[('original',None),('reverse',None),('rotate',None),('mean',None)]+[('permutation',k) for k in range(20)];outputs=[json.loads(line) for line in (O/'outputs.jsonl').read_text(encoding='utf-8').splitlines()];assert len(rows)==76 and len(outputs)==3648;assert [(z['scope'],z['index'],z['control'],z['draw'],z['arm']) for z in outputs]==[(scope,i,kind,draw,arm) for scope,i in rows for kind,draw in views for arm in ('paired','mispaired')]

def all_operations(a,b):
 n,m=len(a),len(b);cost=[[0]*(m+1) for _ in range(n+1)];vectors=[[set() for _ in range(m+1)] for _ in range(n+1)];vectors[0][0]={(0,0,0)}
 for i in range(n+1):
  for j in range(m+1):
   if i==j==0:continue
   choices=[]
   if i:choices.append((i-1,j,(1,0,0)))
   if j:choices.append((i,j-1,(0,1,0)))
   if i and j:choices.append((i-1,j-1,(0,0,int(a[i-1]!=b[j-1]))))
   best=min(cost[u][v]+sum(d) for u,v,d in choices);cost[i][j]=best;vectors[i][j]={tuple(q[k]+d[k] for k in range(3)) for u,v,d in choices if cost[u][v]+sum(d)==best for q in vectors[u][v]}
 V=vectors[-1][-1];return dict(edit_distance=cost[-1][-1],deletions=[min(q[0] for q in V),max(q[0] for q in V)],insertions=[min(q[1] for q in V),max(q[1] for q in V)],substitutions=[min(q[2] for q in V),max(q[2] for q in V)],extrema_are_marginal=True,length_lower_bound=abs(n-m))
old={}
for scope,path in [('source1_fit','results/E153/v1/final_outputs.jsonl'),('source2_exposed_transport','results/E154/v1/outputs.jsonl')]:
 for line in Path(path).read_text(encoding='utf-8').splitlines():
  z=json.loads(line)
  if z['mode']=='greedy' and z['role'] in ('source1_fit','source2_transport'):old[scope,z['index'],z['arm']]=z
original_counts={};ops=0
for out in outputs:
 X,target=rows[out['scope'],out['index']];T=len(X);key=('source1' if out['scope']=='source1_fit' else 'source2')+':'+str(out['index']);assert key==out['control_source_key'] and out['target_codepoints']==target
 if out['control']=='original':order=np.arange(T)
 elif out['control']=='reverse':order=np.arange(T-1,-1,-1)
 elif out['control']=='rotate':order=np.roll(np.arange(T),T//2)
 elif out['control']=='permutation':seed=int.from_bytes(hashlib.sha256(f"E146-v1|{out['draw']}|{key}".encode('utf-8')).digest()[:8],'big');order=np.random.default_rng(seed).permutation(T)
 else:assert out['control']=='mean';order=None
 expected=X[order] if order is not None else np.repeat(X.mean(axis=0)[None,:],T,axis=0);assert out['order']==(order.tolist() if order is not None else None);assert expected.shape==X.shape and np.all(expected[:,-1]==1)
 h=np.tanh(expected@model[out['arm']+'_W1']);logits=np.column_stack([h,np.ones(T)])@model[out['arm']+'_W2'];path=np.argmax(logits,axis=1).tolist();pred=greedy(logits);counts={str(k):path.count(k) for k in sorted(set(path))};N=sum(k!=0 for k in path);R=sum(b!=0 and a==b for a,b in zip(path,path[1:]));assert out['path']==dict(frames=T,blank_frames=T-N,nonblank_frames=N,adjacent_repeated_nonblank=R,decoded_length=N-R,class_counts=counts);assert out['predicted_codepoints']==[alphabet[k] for k in pred] and out['edit_errors']==distance(target,out['predicted_codepoints']) and out['target_length']==len(target)
 identity=(out['scope'],out['index'],out['arm'])
 if out['control']=='original':
  original_counts[identity]=counts;assert out['optimal_operations']==all_operations(target,out['predicted_codepoints']);ops+=1;previous=old[identity];assert previous['predicted_codepoints']==out['predicted_codepoints'] and previous['edit_errors']==out['edit_errors']
 elif out['control']!='mean':assert counts==original_counts[identity]
metrics=load(O/'metrics.json');assert len(metrics)==96
for m in metrics:
 sub=[z for z in outputs if (z['scope'],z['arm'],z['control'],z['draw'])==(m['scope'],m['arm'],m['control'],m['draw'])];target=sum(z['target_length'] for z in sub);err=sum(z['edit_errors'] for z in sub);assert m['lines']==len(sub) and m['target_characters']==target and m['edit_errors']==err and m['CER']==err/target and m['decoded_characters']==sum(z['path']['decoded_length'] for z in sub) and m['nonblank_frames']==sum(z['path']['nonblank_frames'] for z in sub) and m['repeated_nonblank_frames']==sum(z['path']['adjacent_repeated_nonblank'] for z in sub) and m['exact_lines']==sum(z['edit_errors']==0 for z in sub)
s=load(O/'summary.json');assert s['outputs']==3648 and s['full_budget_completed'] and s['original_outputs']==152
for c in s['comparisons']:
 original=next(z for z in metrics if (z['scope'],z['arm'],z['control'])==(c['scope'],'paired','original'));perms=[z['edit_errors'] for z in metrics if (z['scope'],z['arm'],z['control'])==(c['scope'],'paired','permutation')];median=statistics.median(perms);assert c['original']==original and c['permutation_median_errors']==median and c['permutation_min_errors']==min(perms) and c['permutation_max_errors']==max(perms) and c['original_better_than_permutation_count']==sum(original['edit_errors']<v for v in perms) and c['prediction_pass']==(original['edit_errors']<median)
assert s['joint_order_prediction_pass']==all(c['prediction_pass'] for c in s['comparisons'])
for m in load(O/'original_operation_aggregates.json'):
 sub=[z for z in outputs if (z['scope'],z['arm'],z['control'])==(m['scope'],m['arm'],'original')];assert m['length_lower_bound']==sum(z['optimal_operations']['length_lower_bound'] for z in sub) and m['edit_errors']==sum(z['edit_errors'] for z in sub) and m['marginal_ranges_summed']=={kind:[sum(z['optimal_operations'][kind][k] for z in sub) for k in (0,1)] for kind in ('deletions','insertions','substitutions')}
assert r['frozen_utc']<load(O/'execution.json')['created_utc'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=28,control_outputs=3648,metrics=96,original_edit_operation_sets=ops,old_frozen_outputs_identical=152,permutation_path_class_histograms_preserved=76*2*22,prior_unique_hash_checks=len(prior),new_native_data=False,model_refitted=False,exploratory=True));print(load(O/'validation.json'))
