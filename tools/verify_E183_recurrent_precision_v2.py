from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,math,time,subprocess
import numpy as np
from decimal import Decimal,localcontext
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.E183_precision_helpers import frozen_inputs,greedy_labels,ARMS,CODEPOINTS
from src.imaging.recurrent_numerical_audit import scalar_forward
O=Path('results/E183/v2');r=load('data/metadata/E183_preregistration.json');assert not (O/'validation.json').exists() and sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
amendment=load('data/metadata/E183_execution_v2.json')
for p,h in amendment['frozen_files'].items():assert sha(p)==h,p
prefix=load('data/metadata/E183_preserved_prefix_v1.json')
for p,h in prefix['all_partial_files'].items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest','tests.test_recurrent_decimal_reference','tests.test_recurrent_numerical_audit','tests.test_bidirectional_ctc32'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 21 tests' in q.stderr
rows,P=frozen_inputs();manifest=load(O/'matrix_manifest.json');assert len(manifest)==1088;selections={};original={};started=time.perf_counter();max75=max100=Decimal(0)
for line in Path('results/E177/v1/final_outputs.jsonl').read_text(encoding='utf-8').splitlines():
 z=json.loads(line)
 if z['mode']=='greedy':original[z['arm'],z['index']]=z['predicted_codepoints']

def vector_forward(X,P):
 T=len(X);H=P['Uf'].shape[0];f=np.zeros((T,H));b=np.zeros((T,H));inputs=X@P['Wf'];past=np.zeros(H)
 for t in range(T):past=np.tanh(inputs[t]+past@P['Uf']);f[t]=past
 inputs=X@P['Wb'];past=np.zeros(H)
 for t in reversed(range(T)):past=np.tanh(inputs[t]+past@P['Ub']);b[t]=past
 E=np.concatenate([f,b,np.ones((T,1))],axis=1);return E@P['Wo'],f,b

for n,(arm,row) in enumerate((a,z) for a in ARMS for z in rows):
 z=manifest[n];assert z['path']==str((Path('results/E183/v1/matrices') if n<968 else O/'matrices')/f'{n:04d}.npz').replace('\\','/');assert z['matrix']==n and z['arm']==arm and z['index']==row['index'] and z['role']==row['role'] and sha(z['path'])==z['sha256'];X=row['X'][arm.rsplit('_',1)[1]];v,hf,hb=vector_forward(X,P[arm]);s,c=scalar_forward(X,P[arm]);F=np.load(z['path']);expected=dict(vector=v,scalar=s,vector_hf=hf,vector_hb=hb,scalar_hf=c[1],scalar_hb=c[2]);assert set(F.files)==set(expected)
 for k,values in expected.items():assert np.array_equal(F[k],values),(n,k)
 d=float(np.max(np.abs(v-s)));assert z['maximum_emission_difference']==d and z['maximum_hidden_difference']==max(float(np.max(np.abs(hf-c[1]))),float(np.max(np.abs(hb-c[2])))) and z['original_1e_10_gate_pass']==(d<=1e-10) and z['frame_argmax_changes']==int(np.count_nonzero(np.argmax(v,axis=1)!=np.argmax(s,axis=1))) and z['vector_greedy']==greedy_labels(v) and z['scalar_greedy']==greedy_labels(s) and z['greedy_changed']==(greedy_labels(v)!=greedy_labels(s)) and z['original_vector_greedy_reproduced'] and [CODEPOINTS[k] for k in greedy_labels(v)]==original[arm,z['index']]
 for name,values in expected.items():
  if '_h' in name:assert z['saturation_fraction'][name]==float(np.mean(np.abs(values)>.99))
 if d>1e-10 and arm not in selections:selections[arm]=n
 if (n+1)%40==0:print(dict(matrices_verified=n+1,total=1088,seconds=time.perf_counter()-started),flush=True)
for a in ARMS:
 if a not in selections:selections[a]=next(z['matrix'] for z in manifest if z['arm']==a)
assert load(O/'selected_cases.json')==selections;parameters=load(O/'parameter_diagnostics.json')
for a in ARMS:
 z=parameters[a];assert z['maximum_absolute_parameter']==max(float(np.max(np.abs(p))) for p in P[a].values())
 for k in ('Uf','Ub'):assert abs(z['recurrent_spectral_norm'][k]-float(np.linalg.norm(P[a][k],2)))<=1e-10 and z['recurrent_Frobenius_norm'][k]==float(np.linalg.norm(P[a][k]))
comparisons=load(O/'decimal_comparisons.json');assert len(comparisons)==4
for a,index in selections.items():
 z=manifest[index];row=next(x for x in rows if x['index']==z['index']);X=row['X'][a.rsplit('_',1)[1]];T,D=X.shape;H=P[a]['Uf'].shape[0];saved={};converted={}
 with localcontext() as context:
  context.prec=110;zero=Decimal(0);one=Decimal(1);two=Decimal(2);A=[[Decimal.from_float(float(q)) for q in line] for line in X];W={k:[[Decimal.from_float(float(q)) for q in line] for line in array] for k,array in P[a].items()}
  for precision in (75,100):
   obj=load(O/'decimal'/f'{a}_{precision}.json');assert obj['arm']==a and obj['matrix']==index and obj['index']==z['index'] and obj['precision']==precision;saved[precision]=obj;logits=[[Decimal(q) for q in line] for line in obj['logits']];hidden={k:[[Decimal(q) for q in line] for line in values] for k,values in obj['hidden'].items()};assert len(logits)==T and all(len(line)==32 for line in logits) and set(hidden)=={'f','b'} and all(len(values)==T and all(len(line)==H for line in values) for values in hidden.values());residual=zero
   for suffix in ('f','b'):
    for t in range(T):
     neighbor=t-1 if suffix=='f' else t+1;prior=hidden[suffix][neighbor] if 0<=neighbor<T else [zero]*H
     for j in range(H):
      value=sum((A[t][d]*W['W'+suffix][d][j] for d in reversed(range(D))),zero)+sum((prior[k]*W['U'+suffix][k][j] for k in reversed(range(H))),zero);e=(two*value).exp();predicted=(e-one)/(e+one);residual=max(residual,abs(predicted-hidden[suffix][t][j]))
   for t in range(T):
    E=hidden['f'][t]+hidden['b'][t]+[one]
    for c in range(32):predicted=sum((E[j]*W['Wo'][j][c] for j in reversed(range(2*H+1))),zero);residual=max(residual,abs(predicted-logits[t][c]))
   assert residual<=Decimal('1e-60' if precision==75 else '1e-70'),(a,precision,residual)
   if precision==75:max75=max(max75,residual)
   else:max100=max(max100,residual)
   converted[precision]=np.array(logits,dtype=np.float64)
  difference=max(abs(Decimal(x)-Decimal(y)) for line,other in zip(saved[75]['logits'],saved[100]['logits']) for x,y in zip(line,other))
 F=np.load(O/'decimal'/f'{a}_float64.npz');assert np.array_equal(F['decimal75'],converted[75]) and np.array_equal(F['decimal100'],converted[100]);q=next(q for q in comparisons if q['arm']==a);old=np.load(z['path']);high=converted[100];assert q['matrix']==index and q['index']==z['index'] and Decimal(q['precision_difference'])==difference and q['precision_prediction_pass']==(difference<=Decimal('1e-30')) and q['decimal100_greedy']==greedy_labels(high)
 for prefix in ('vector','scalar'):
  assert q[prefix+'_maximum_reference_difference']==float(np.max(np.abs(old[prefix]-high))) and q[prefix+'_greedy_agrees']==(greedy_labels(old[prefix])==greedy_labels(high)) and q[prefix+'_frame_argmax_changes']==int(np.count_nonzero(np.argmax(old[prefix],axis=1)!=np.argmax(high,axis=1)))
 print(dict(decimal_residual_verified=a,seconds=time.perf_counter()-started),flush=True)
s=load(O/'summary.json');assert s==dict(matrices=1088,original_scalar_gate_failures=sum(not z['original_1e_10_gate_pass'] for z in manifest),maximum_emission_difference=max(z['maximum_emission_difference'] for z in manifest),matrices_with_frame_argmax_changes=sum(z['frame_argmax_changes']>0 for z in manifest),matrices_with_greedy_changes=sum(z['greedy_changed'] for z in manifest),original_vector_greedy_outputs_reproduced=1088,decimal_selected_cases=4,all_precision_predictions_pass=all(z['precision_prediction_pass'] for z in comparisons),original_E177_gate_changed=False,E177_original_validation_pass_exists=False,weights_features_outputs_changed=False,held_out_text_parsed=False);prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=21,matrices_bit_exact_reconstructed=1088,original_vector_greedy_reproduced=1088,decimal_selected_cases_verified=4,decimal_precision_files_verified=8,maximum_decimal75_equation_residual=str(max75),maximum_decimal100_equation_residual=str(max100),prior_unique_hash_checks=len(prior),original_E177_numerical_gate_changed=False,original_E177_validation_pass_exists=False,held_out_text_parsed=False));print(load(O/'validation.json'))
