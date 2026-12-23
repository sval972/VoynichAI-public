from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,time,hashlib
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E183_precision_helpers import frozen_inputs,greedy_labels,ARMS,CODEPOINTS
from src.imaging.bidirectional_ctc32 import forward_bidirectional32
from src.imaging.recurrent_numerical_audit import scalar_forward
from src.imaging.recurrent_decimal_reference import decimal_forward
from src.imaging.native_checkpoint_io import native_verified_npz
O=Path('results/E183/v2');r=load('data/metadata/E183_preregistration.json');assert sha(r['protocol'])==r['sha256'] and not (O/'matrix_manifest.json').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
amendment=load('data/metadata/E183_execution_v2.json')
for p,h in amendment['frozen_files'].items():assert sha(p)==h,p
prefix=load('data/metadata/E183_preserved_prefix_v1.json')
for p,h in prefix['all_partial_files'].items():assert sha(p)==h,p
rows,P=frozen_inputs();(O/'matrices').mkdir();(O/'decimal').mkdir();started=time.perf_counter();records=[];selections={};original={}
for line in Path('results/E177/v1/final_outputs.jsonl').read_text(encoding='utf-8').splitlines():
 z=json.loads(line)
 if z['mode']=='greedy':original[z['arm'],z['index']]=z['predicted_codepoints']
parameters={a:dict(maximum_absolute_parameter=max(float(np.max(np.abs(p))) for p in P[a].values()),recurrent_spectral_norm={k:float(np.linalg.norm(P[a][k],2)) for k in ('Uf','Ub')},recurrent_Frobenius_norm={k:float(np.linalg.norm(P[a][k])) for k in ('Uf','Ub')}) for a in ARMS};dump(O/'parameter_diagnostics.json',parameters)
for arm in ARMS:
 kind=arm.rsplit('_',1)[1]
 for row in rows:
  X=row['X'][kind];index=len(records)
  if index<prefix['complete_matrices']:
   path=Path('results/E183/v1/matrices')/f'{index:04d}.npz'
   with np.load(path) as F:vector=F['vector'].copy();scalar=F['scalar'].copy();vc=(None,F['vector_hf'].copy(),F['vector_hb'].copy());sc=(None,F['scalar_hf'].copy(),F['scalar_hb'].copy())
  else:
   vector,vc=forward_bidirectional32(X,P[arm]);scalar,sc=scalar_forward(X,P[arm]);path=O/'matrices'/f'{index:04d}.npz';native_verified_npz(path,dict(vector=vector,scalar=scalar,vector_hf=vc[1],vector_hb=vc[2],scalar_hf=sc[1],scalar_hb=sc[2]))
  assert vector.shape==(len(X),32);delta=np.abs(vector-scalar);d=float(delta.max());a=greedy_labels(vector);b=greedy_labels(scalar);assert [CODEPOINTS[k] for k in a]==original[arm,row['index']];z=dict(matrix=index,arm=arm,index=row['index'],role=row['role'],T=len(X),path=path.as_posix(),sha256=sha(path),maximum_emission_difference=d,maximum_hidden_difference=max(float(np.max(np.abs(vc[k]-sc[k]))) for k in (1,2)),frame_argmax_changes=int(np.count_nonzero(np.argmax(vector,axis=1)!=np.argmax(scalar,axis=1))),vector_greedy=a,scalar_greedy=b,greedy_changed=a!=b,original_vector_greedy_reproduced=True,original_1e_10_gate_pass=d<=1e-10,saturation_fraction={name:float(np.mean(np.abs(values)>.99)) for name,values in (('vector_hf',vc[1]),('vector_hb',vc[2]),('scalar_hf',sc[1]),('scalar_hb',sc[2]))});records.append(z)
  if d>1e-10 and arm not in selections:selections[arm]=index
  if len(records)%20==0:dump(O/'progress.json',dict(matrices=len(records),total=1088,seconds=time.perf_counter()-started));print(dict(matrices=len(records),gate_failures=sum(not z['original_1e_10_gate_pass'] for z in records),maximum_difference=max(z['maximum_emission_difference'] for z in records),seconds=time.perf_counter()-started),flush=True)
 if arm not in selections:selections[arm]=next(z['matrix'] for z in records if z['arm']==arm)
dump(O/'matrix_manifest.json',records);dump(O/'selected_cases.json',selections);decimalrecords=[]
for arm,index in selections.items():
 z=records[index];row=next(x for x in rows if x['index']==z['index']);X=row['X'][arm.rsplit('_',1)[1]];saved={};converted={}
 for precision in (75,100):
  logits,states=decimal_forward(X,P[arm],precision);obj=dict(precision=precision,arm=arm,index=z['index'],matrix=index,logits=[[str(q) for q in line] for line in logits],hidden={k:[[str(q) for q in line] for line in v] for k,v in states.items()});path=O/'decimal'/f'{arm}_{precision}.json';dump(path,obj);saved[precision]=obj;converted[precision]=np.array(logits,dtype=np.float64)
 from decimal import Decimal,localcontext
 with localcontext() as context:
  context.prec=110;difference=max(abs(Decimal(a)-Decimal(b)) for line,other in zip(saved[75]['logits'],saved[100]['logits']) for a,b in zip(line,other))
 prior=np.load(z['path']);high=converted[100];path=O/'decimal'/f'{arm}_float64.npz';native_verified_npz(path,dict(decimal75=converted[75],decimal100=high));decimalrecords.append(dict(arm=arm,matrix=index,index=z['index'],precision_difference=str(difference),precision_prediction_pass=difference<=Decimal('1e-30'),vector_maximum_reference_difference=float(np.max(np.abs(prior['vector']-high))),scalar_maximum_reference_difference=float(np.max(np.abs(prior['scalar']-high))),decimal100_greedy=greedy_labels(high),vector_greedy_agrees=greedy_labels(prior['vector'])==greedy_labels(high),scalar_greedy_agrees=greedy_labels(prior['scalar'])==greedy_labels(high),vector_frame_argmax_changes=int(np.count_nonzero(np.argmax(prior['vector'],axis=1)!=np.argmax(high,axis=1))),scalar_frame_argmax_changes=int(np.count_nonzero(np.argmax(prior['scalar'],axis=1)!=np.argmax(high,axis=1)))));print(dict(decimal_arm=arm,precision_difference=str(difference),seconds=time.perf_counter()-started),flush=True)
dump(O/'decimal_comparisons.json',decimalrecords);dump(O/'summary.json',dict(matrices=1088,original_scalar_gate_failures=sum(not z['original_1e_10_gate_pass'] for z in records),maximum_emission_difference=max(z['maximum_emission_difference'] for z in records),matrices_with_frame_argmax_changes=sum(z['frame_argmax_changes']>0 for z in records),matrices_with_greedy_changes=sum(z['greedy_changed'] for z in records),original_vector_greedy_outputs_reproduced=1088,decimal_selected_cases=4,all_precision_predictions_pass=all(z['precision_prediction_pass'] for z in decimalrecords),original_E177_gate_changed=False,E177_original_validation_pass_exists=Path('results/E177/v1/validation.json').exists(),weights_features_outputs_changed=False,held_out_text_parsed=False));dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),CPU_only=True));print(load(O/'summary.json'))
