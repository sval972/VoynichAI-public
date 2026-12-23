from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from src.imaging.feature_order_controls import feature_control
from src.imaging.line_ctc_control import score_rows,encode
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E146/v1');r=load('data/metadata/E146_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
features=np.load('results/E145/v1/features.npz');weights=np.load('results/E145/v1/checkpoints/epoch_060.npz');contract=load('results/E143/v1/line_contract.json');source=[dict(index=z['index'],role=z['role'],features=features[f'line_{z["index"]:03d}'],target_labels=encode(z['eligibility']['codepoints'])) for z in contract if z['eligibility']['eligible']];controls=[('original',None),('reverse',None),('rotate',None),('mean',None)]+[('permutation',d) for d in range(20)];output=[];metrics=[];orders=[]
for kind,draw in controls:
 rows=[]
 for row in source:
  X,order=feature_control(row['features'],kind,row['index'],draw);rows.append(dict(row,features=X));orders.append(dict(kind=kind,draw=draw,index=row['index'],order=order,T=len(X),mean_preserved=bool(np.allclose(X.mean(axis=0),row['features'].mean(axis=0),atol=1e-12,rtol=1e-12)),exact_feature_multiset_preserved=kind!='mean'))
 for arm in ('paired','mispaired'):
  for role in ('fit','development'):
   outputs,metric=score_rows([z for z in rows if z['role']==role],weights[arm+'_W']);metrics.append(dict(kind=kind,draw=draw,arm=arm,role=role,**metric))
   for out in outputs:output.append(dict(kind=kind,draw=draw,arm=arm,**out))
dump(O/'outputs.json',output);dump(O/'metrics.json',metrics);dump(O/'row_orders.json',orders)
def m(kind,draw=None,arm='paired',role='development'):return next(z for z in metrics if (z['kind'],z['draw'],z['arm'],z['role'])==(kind,draw,arm,role))
original=m('original')['edit_errors'];perm=[m('permutation',d)['edit_errors'] for d in range(20)];median=float(np.median(perm));summary=dict(controls=len(controls),feature_rows_per_control=42,output_rows=len(output),original_paired_development_errors=original,reverse_paired_development_errors=m('reverse')['edit_errors'],rotate_paired_development_errors=m('rotate')['edit_errors'],mean_paired_development_errors=m('mean')['edit_errors'],permutation_paired_development_errors=perm,permutation_median_errors=median,original_strictly_better_than_permutation_draws=sum(original<v for v in perm),target_development_codepoints=359,primary_ordering_prediction_pass=original<m('reverse')['edit_errors'] and original<m('mean')['edit_errors'] and original<median,model_fitted=False,adaptive_one_page_development=True);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),model_fitted=False,new_native_data=False,source_edits=False));print(summary)
