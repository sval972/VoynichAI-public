from pathlib import Path
import json,numpy as np
for s in ['fit01','fit02','fit03','fit04']:
 O=Path('results/E160/v1')/s;z=[q for q in json.loads((O/'line_contract.json').read_text()) if q['evaluation_ready']];f=np.load(O/'features.npz');bad=[]
 for i,q in enumerate(z):
  v=z[(i+1)%len(z)]['target_codepoints'];m=len(v)+sum(a==b for a,b in zip(v,v[1:]));T=len(f[q['feature_key']])
  if T<m:bad.append([q['index'],T,m])
 print(s,'cyclic_mispair_infeasible',bad,'Tmin/max',min(q['feature_T'] for q in z),max(q['feature_T'] for q in z))
