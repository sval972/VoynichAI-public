from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,time,json
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from src.imaging.frozen_decoder_audit import audit_logits
from src.imaging.line_ctc_control import encode,decode
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E150/v1');r=load('data/metadata/E150_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
started=time.perf_counter();features=np.load('results/E145/v1/features.npz');weights=np.load('results/E145/v1/checkpoints/epoch_060.npz');rows=[z for z in load('results/E143/v1/line_contract.json') if z['eligibility']['eligible']];tasks=[]
for B in (1,8,32):
 for arm,view in [('paired','actual'),('mispaired','actual'),('paired','blank')]:
  for row in rows:
   if view=='blank' and row['role']!='development':continue
   tasks.append((B,arm,view,row))
work=sum(len(features[f'line_{row["index"]:03d}'])*B*29 for B,arm,view,row in tasks);pf=dict(tasks=len(tasks),branch_work=work,branch_cap=40000000,cap_pass=work<=40000000,max_T=max(len(features[f'line_{row["index"]:03d}']) for row in rows));dump(O/'preflight.json',pf);assert pf['cap_pass'] and pf['max_T']<=512;dump(O/'execution_start.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),CPU_only=True,exploratory=True));outputs=[]
with (O/'outputs.jsonl').open('x',encoding='utf-8') as f:
 for B,arm,view,row in tasks:
  X=features[f'line_{row["index"]:03d}'].copy()
  if view=='blank':X[:,:-1]=0
  target=encode(row['eligibility']['codepoints']);out=audit_logits(X@weights[arm+'_W'],target,B);out.update(beam_size=B,arm=arm,view=view,index=row['index'],role=row['role'],target_codepoints=row['eligibility']['codepoints'],predicted_codepoints=decode(out['result']['labels']));outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if len(outputs)%10==0:dump(O/'progress.json',dict(completed=len(outputs),total=len(tasks),seconds=time.perf_counter()-started,last=dict(beam=B,arm=arm,view=view,index=row['index'])));print(dict(completed=len(outputs),total=len(tasks),seconds=round(time.perf_counter()-started,2)),flush=True)
  if time.perf_counter()-started>=600:break
metrics=[]
for B in (1,8,32):
 for arm,view in [('paired','actual'),('mispaired','actual'),('paired','blank')]:
  for role in ('fit','development'):
   subset=[z for z in outputs if (z['beam_size'],z['arm'],z['view'],z['role'])==(B,arm,view,role)]
   if not subset:continue
   total=sum(z['target_length'] for z in subset);metrics.append(dict(beam_size=B,arm=arm,view=view,role=role,lines=len(subset),target_codepoints=total,decoded_codepoints=sum(z['decoded_length'] for z in subset),edit_errors=sum(z['edit_errors'] for z in subset),CER=sum(z['edit_errors'] for z in subset)/total,exact_lines=sum(z['edit_errors']==0 for z in subset),rows_with_exact_probability_gain=sum(z['selected_minus_greedy_log_probability']>1e-10 for z in subset),stored_probability_bounds_pass=all(z['result']['stored_log_probability']<=z['exact_selected_log_probability']+1e-8 for z in subset)))
dump(O/'metrics.json',metrics);full=len(outputs)==len(tasks);paired=next((z for z in metrics if (z['beam_size'],z['arm'],z['view'],z['role'])==(32,'paired','actual','development')),None);P1=full and paired is not None and paired['rows_with_exact_probability_gain']>0;P2=full and paired is not None and paired['edit_errors']<329 and paired['decoded_codepoints']>47;summary=dict(full_budget_completed=full,outputs=len(outputs),tasks=len(tasks),paired_development_beam32=paired,probability_prediction_pass=P1,error_and_length_prediction_pass=P2,joint_diagnostic_prediction_pass=P1 and P2,exploratory_development=True,model_fitted=False,previous_frozen_readiness_claims_changed=False);dump(O/'summary.json',summary);dump(O/'execution.json',dict(status='complete' if full else 'wall_cap_partial',created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,CPU_only=True,GPU_used=False,new_native_data=False,source_edits=False,total_artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(summary,flush=True)
