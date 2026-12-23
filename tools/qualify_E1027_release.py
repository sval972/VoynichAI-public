from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1027_io as io
from tools.E1027_lifecycle import render,exact_return,runtime
q=io.read('data/metadata/E1027_qualification.json');assert q['status']=='PASS'
for p,h in q['bindings'].items():assert io.sha(p)==h
checks=[]
for variant in ['mixed','supported']:
 a=io.read(io.BASE+'/qualification/v1/'+variant+'_audit.json');raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode()),raw)
 for bad in [dict(exit_code=1,output=raw.decode()),dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
  try:exact_return(bad,raw);raise RuntimeError('bad original return accepted')
  except ValueError:pass
 checks.append(variant+'_whole_return')
a=copy.deepcopy(a);a['projection']=None;a['prediction_pass']=a['secondary_prediction_pass']=None;assert exact_return(dict(exit_code=0,output=render(a).decode()),render(a));checks.append('unknown_whole_return')
r=runtime();assert len(r)>=2 and len({v['path'] for v in r})==len(r)
paths=['tools/E1027_lifecycle.py','tools/qualify_E1027_release.py','tools/E1017_runtime.py','tools/E1012_runtime_v2.py','data/metadata/E1027_qualification.json'];io.write('data/metadata/E1027_release_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,runtime_files=r,actual_grid_run=False,bindings={p:io.sha(p) for p in paths}));print('E1027 original whole aggregate/runtime release qualification PASS; actual grid absent.')
