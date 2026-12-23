from pathlib import Path
from datetime import datetime,timezone
import sys,itertools,math
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from src.imaging.ctc_numpy import loss_gradient
from tests.test_ctc_numpy import brute
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E144/v1');r=load('data/metadata/E144_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['code'].items():assert sha(p)==h
cases=[]
for C in (2,3):
 for T in range(5):
  rng=np.random.default_rng(14400+100*C+T);a=rng.normal(0,1,(T,C))
  for L in range(4):
   for target in itertools.product(range(1,C),repeat=L):
    minimum=L+sum(x==y for x,y in zip(target,target[1:]))
    if T<minimum:continue
    loss,g=loss_gradient(a,target);exact,eg=brute(a,target);cases.append(dict(C=C,T=T,target=list(target),loss=loss,exact_loss=exact,loss_error=abs(loss-exact),gradient_max_error=float(np.max(np.abs(g-eg))) if g.size else 0,gradient_row_sum_max=float(np.max(np.abs(g.sum(axis=1)))) if g.size else 0))
num=[];rng=np.random.default_rng(194144);targets=[[],[1],[2],[1,2],[2,1],[1,1],[2,2]];eps=1e-5
for k in range(30):
 a=rng.normal(0,2,(4,3));target=targets[k%len(targets)];loss,g=loss_gradient(a,target);numeric=np.zeros_like(a)
 for index in np.ndindex(a.shape):
  plus=a.copy();minus=a.copy();plus[index]+=eps;minus[index]-=eps;numeric[index]=(loss_gradient(plus,target)[0]-loss_gradient(minus,target)[0])/(2*eps)
 num.append(dict(case=k,target=target,loss=loss,entries=a.size,max_error=float(np.max(np.abs(numeric-g)))))
extreme=[]
for scale in (100,1000):
 a=scale*np.array([[1,-1,.5],[-1,1,-.5],[1,-1,.5],[-1,1,-.5]],dtype=float)
 for target in ([1],[2],[1,1],[1,2]):
  loss,g=loss_gradient(a,target);exact,eg=brute(a,target);extreme.append(dict(scale=scale,target=target,loss=loss,loss_error=abs(loss-exact),gradient_max_error=float(np.max(np.abs(g-eg)))))
dump(O/'exhaustive_cases.json',cases);dump(O/'numerical_gradients.json',num);dump(O/'extreme_cases.json',extreme);summary=dict(exhaustive_cases=len(cases),numerical_gradient_cases=len(num),numerical_gradient_entries=sum(z['entries'] for z in num),extreme_cases=len(extreme),max_exhaustive_loss_error=max(z['loss_error'] for z in cases),max_exhaustive_gradient_error=max(z['gradient_max_error'] for z in cases),max_numerical_gradient_error=max(z['max_error'] for z in num),max_extreme_loss_error=max(z['loss_error'] for z in extreme),max_extreme_gradient_error=max(z['gradient_max_error'] for z in extreme));summary['primary_correctness_prediction_pass']=summary['max_exhaustive_loss_error']<1e-10 and summary['max_exhaustive_gradient_error']<1e-10 and summary['max_numerical_gradient_error']<2e-6 and summary['max_extreme_loss_error']<1e-8 and summary['max_extreme_gradient_error']<1e-8;dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),source_data_used=False,model_fitted=False));print(summary)
