from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1020_io as io
from tools.E1020_lifecycle import render,exact_return,runtime
def main():
 q=io.read('data/metadata/E1020_qualification.json');assert q['status']=='PASS'
 for p,h in q['bindings'].items():assert io.sha(p)==h
 checks=[]
 for variant in ['positive','negative','error','overcap','badindex']:
  a=io.read(io.BASE+'/qualification/process_v1/'+variant+'/audit.json');raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode()),raw)
  for bad in [dict(exit_code=1,output=raw.decode()),dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
   try:exact_return(bad,raw);raise RuntimeError('bad original return accepted')
   except ValueError:pass
  checks.append(variant+'_whole_return')
 path=io.BASE+'/qualification/no_overwrite.json';io.write(path,dict(owned=True));h=io.sha(path)
 try:io.write(path,dict(replacement=True));raise RuntimeError('overwrite accepted')
 except FileExistsError:pass
 assert io.sha(path)==h;checks.append('exclusive_artifacts')
 code=io.local('data/metadata/E1020_capture_code.js.txt').read_text();assert code.count('tools.web__run(args)')==1 and 'verify_E1020_capture_ready_OP.py' in code and 'E1020_original_capture' in code
 assert not io.local(io.BASE+'/raw').exists() and not io.local(io.BASE+'/tool_intent.json').exists() and not io.local(io.BASE+'/run').exists();checks.append('capture_orchestration_no_actual_call_or_intent')
 r=runtime();assert len(r)>=2 and len({v['path'] for v in r})==len(r)
 paths=['tools/E1020_lifecycle.py','tools/qualify_E1020_release.py','tools/E1017_runtime.py','tools/E1012_runtime_v2.py','data/metadata/E1020_qualification.json','data/metadata/E1020_capture_code.js.txt'];io.write('data/metadata/E1020_release_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,runtime_files=r,no_actual_external_call=True,bindings={p:io.sha(p) for p in paths}));print('E1020 reading/runtime/exclusive capture release qualification PASS; no actual query/intent.')
if __name__=='__main__':main()
