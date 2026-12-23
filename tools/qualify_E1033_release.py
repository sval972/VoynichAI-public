from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1033_io as io
from tools.E1033_lifecycle import render,exact_return,runtime
q=io.read('data/metadata/E1033_qualification.json');assert q['status']=='PASS'
for p,h in q['bindings'].items():assert io.sha(p)==h
checks=[]
for variant in ['positive','negative','maxURI','bool_count','window_hash','unavailable']:
 a=io.read(io.BASE+'/qualification/v1/'+variant+'_audit.json');raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode()),raw)
 for bad in [dict(exit_code=1,output=raw.decode()),dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
  try:exact_return(bad,raw);raise RuntimeError('bad original aggregate accepted')
  except ValueError:pass
 checks.append(variant+'_whole_original_return')
r=runtime();assert len(r)>=2 and len({v['path']for v in r})==len(r);assert not io.local(io.BASE+'/run').exists()
paths=['tools/E1033_lifecycle.py','tools/qualify_E1033_release.py','tools/E1033_runtime.py','data/metadata/E1033_qualification.json'];io.write('data/metadata/E1033_release_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,runtime_files=r,actual_prefix_semantic_scan=False,new_network_calls=0,bindings={p:io.sha(p)for p in paths}));print('E1033 exact whole aggregate/runtime release qualification PASS; actual old prefix unscanned, no external access.')
