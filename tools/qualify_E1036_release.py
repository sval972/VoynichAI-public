from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1036_io as io
from tools.E1036_lifecycle import render,exact_return,runtime
q=io.read('data/metadata/E1036_qualification.json');assert q['status']=='PASS'
for p,h in q['bindings'].items():assert io.sha(p)==h
checks=[]
for variant in ['positive','negative','unavailable','invalid_ZIP','absent_MIME_ZIP','absent_MIME_nonZIP','byte0_signature']:
 a=io.read(io.BASE+'/qualification/v1/pipeline_'+variant+'/audit.json');raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode()),raw)
 for bad in [dict(exit_code=1,output=raw.decode()),dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
  try:exact_return(bad,raw);raise RuntimeError('bad whole return accepted')
  except ValueError:pass
 checks.append(variant+'_whole_return')
r=runtime();assert len(r)>=2 and len({v['path']for v in r})==len(r);assert not io.local(io.BASE+'/raw').exists()and not io.local(io.BASE+'/tool_intent.json').exists()
paths=['tools/E1036_lifecycle.py','tools/qualify_E1036_release.py','tools/E1036_runtime.py','data/metadata/E1036_qualification.json','experiments/E1036_UJI_OPAQUE_BUNDLE_DIRECTORY_PROTOCOL.md'];io.write('data/metadata/E1036_release_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,runtime_files=r,actual_GET_calls=0,bindings={p:io.sha(p)for p in paths}));print('E1036 whole aggregate/runtime release qualification PASS; no actual source request.')
