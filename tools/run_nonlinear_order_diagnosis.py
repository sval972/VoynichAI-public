from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,json,time,statistics
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.nonlinear_ctc import forward
from src.imaging.feature_order_controls import feature_control
from src.imaging.path_diagnosis import path_counts,optimal_operation_ranges
from src.imaging.ctc_numpy import edit_distance
from src.imaging.line_ctc_control import encode,decode
O=Path('results/E155/v1');r=load('data/metadata/E155_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
model=np.load(r['model_path']);rows=[]
for scope,contract,featurefile in [('source1_fit','results/E143/v1/line_contract.json','results/E145/v1/features.npz'),('source2_exposed_transport','results/E154/v1/line_contract.json','results/E154/v1/features.npz')]:
 F=np.load(featurefile)
 for z in load(contract):
  ready=z['eligibility']['eligible'] if scope=='source1_fit' else z['evaluation_ready']
  if ready:rows.append(dict(scope=scope,index=z['index'],target=encode(z['eligibility']['codepoints']),X=F[f'line_{z["index"]:03d}']))
assert len(rows)==76;views=[('original',None),('reverse',None),('rotate',None),('mean',None)]+[('permutation',d) for d in range(20)];start=time.perf_counter();outputs=[]
with (O/'outputs.jsonl').open('x',encoding='utf-8') as f:
 for row in rows:
  for kind,draw in views:
   key=('source1' if row['scope']=='source1_fit' else 'source2')+':'+str(row['index']);X,order=feature_control(row['X'],kind,key,draw)
   for arm in ('paired','mispaired'):
    logits=forward(X,{name:model[arm+'_'+name] for name in ('W1','W2')})[0];counts,pred=path_counts(np.argmax(logits,axis=1).tolist());out=dict(scope=row['scope'],index=row['index'],arm=arm,control=kind,draw=draw,control_source_key=key,order=order,target_codepoints=decode(row['target']),predicted_codepoints=decode(pred),target_length=len(row['target']),edit_errors=edit_distance(row['target'],pred),path=counts)
    if kind=='original':out['optimal_operations']=optimal_operation_ranges(row['target'],pred)
    outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
    if len(outputs)%200==0:f.flush();dump(O/'progress.json',dict(outputs=len(outputs),planned=3648,seconds=time.perf_counter()-start))
   if time.perf_counter()-start>=180:break
  if time.perf_counter()-start>=180:break
metrics=[]
for scope in ('source1_fit','source2_exposed_transport'):
 for arm in ('paired','mispaired'):
  for kind,draw in views:
   subset=[z for z in outputs if (z['scope'],z['arm'],z['control'],z['draw'])==(scope,arm,kind,draw)];n=sum(z['target_length'] for z in subset);errors=sum(z['edit_errors'] for z in subset);metrics.append(dict(scope=scope,arm=arm,control=kind,draw=draw,lines=len(subset),target_characters=n,edit_errors=errors,CER=errors/n if n else None,decoded_characters=sum(z['path']['decoded_length'] for z in subset),nonblank_frames=sum(z['path']['nonblank_frames'] for z in subset),repeated_nonblank_frames=sum(z['path']['adjacent_repeated_nonblank'] for z in subset),exact_lines=sum(z['edit_errors']==0 for z in subset)))
dump(O/'metrics.json',metrics);full=len(outputs)==3648;comparisons=[]
for scope in ('source1_fit','source2_exposed_transport'):
 original=next(z for z in metrics if (z['scope'],z['arm'],z['control'])==(scope,'paired','original'));perms=[z for z in metrics if (z['scope'],z['arm'],z['control'])==(scope,'paired','permutation')];median=statistics.median(z['edit_errors'] for z in perms);comparisons.append(dict(scope=scope,original=original,permutation_median_errors=median,permutation_min_errors=min(z['edit_errors'] for z in perms),permutation_max_errors=max(z['edit_errors'] for z in perms),original_better_than_permutation_count=sum(original['edit_errors']<z['edit_errors'] for z in perms),prediction_pass=full and original['edit_errors']<median))
operations=[]
for scope in ('source1_fit','source2_exposed_transport'):
 for arm in ('paired','mispaired'):
  subset=[z for z in outputs if (z['scope'],z['arm'],z['control'])==(scope,arm,'original')];operations.append(dict(scope=scope,arm=arm,length_lower_bound=sum(z['optimal_operations']['length_lower_bound'] for z in subset),edit_errors=sum(z['edit_errors'] for z in subset),marginal_ranges_summed={kind:[sum(z['optimal_operations'][kind][k] for z in subset) for k in (0,1)] for kind in ('deletions','insertions','substitutions')},ranges_not_jointly_attainable=True))
dump(O/'original_operation_aggregates.json',operations);s=dict(outputs=len(outputs),planned_outputs=3648,full_budget_completed=full,comparisons=comparisons,joint_order_prediction_pass=all(z['prediction_pass'] for z in comparisons),original_outputs=152,no_refit=True,new_source_data=False,new_native_data=False,exploratory=True);dump(O/'summary.json',s);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start,CPU_only=True,total_new_artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(s)
