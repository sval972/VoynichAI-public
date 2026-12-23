from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1026_io as io
from tools.E1026_lifecycle import render,exact_return,runtime
def main():
 q=io.read('data/metadata/E1026_qualification.json');assert q['status']=='PASS'
 for p,h in q['bindings'].items():assert io.sha(p)==h
 a=io.read(io.BASE+'/qualification/v1/positive_audit.json');raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode()),raw)
 for bad in [dict(exit_code=True,output=raw.decode()),dict(exit_code=1,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
  try:exact_return(bad,raw);raise RuntimeError('bad original return accepted')
  except ValueError:pass
 a=copy.deepcopy(a);a['projection']=None;a['prediction_pass']=None;assert exact_return(dict(exit_code=0,output=render(a).decode()),render(a));r=runtime();assert len(r)>=2 and len({e['path'] for e in r})==len(r)
 assert not io.local(io.BASE+'/raw').exists() and not io.local(io.BASE+'/tool_intent.json').exists();paths=['tools/E1026_lifecycle.py','tools/E1026_runtime.py','tools/qualify_E1026_release.py','tools/E1013_lifecycle.py','tools/E1013_io.py','data/metadata/E1026_qualification.json'];io.write('data/metadata/E1026_release_qualification.json',dict(utc=io.now(),status='PASS',checks=['positive_and_unknown_whole_aggregate','strict_original_return','runtime','no_actual_HEAD_or_intent'],runtime_files=r,actual_HEAD_calls=0,bindings={p:io.sha(p) for p in paths}));print('E1026 whole-aggregate/runtime release qualification PASS; no actual HEAD or source intent.')
if __name__=='__main__':main()
