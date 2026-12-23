from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1017_io as io
from tools.E1017_lifecycle import render,exact_return
from tools.E1017_runtime import runtime
def main():
 for name in ['fixed','formats','process']:
  q=io.read('data/metadata/E1017_'+name+'_qualification.json');assert q['status']=='PASS'
  for p,h in q['bindings'].items():assert io.sha(p)==h
 root=io.BASE+'/qualification/release_v1';io.local(root).mkdir(exist_ok=False);checks=[]
 for name,source in [('positive','full52'),('negative','swapped'),('format_unknown','bad_grammar'),('mapping_unknown','zero_axis')]:
  a=io.read(io.BASE+'/qualification/formats_v1/'+source+'/audit.json');raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode('ascii')),raw);assert b'owned_character' not in raw and b'field3' not in raw;io.local(root+'/'+name+'.txt').open('xb').write(raw)
  for bad in [dict(exit_code=1,output=raw.decode()),dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
   try:exact_return(bad,raw);raise RuntimeError('bad original return accepted')
   except ValueError:pass
  checks.append('original_return_'+name)
 a=copy.deepcopy(a);a['P1']='X'*5000
 try:render(a);raise RuntimeError('oversize aggregate accepted')
 except ValueError:pass
 r=runtime();assert len(r)>=8 and len({e['path'] for e in r})==len(r);paths=['tools/E1017_lifecycle.py','tools/E1017_runtime.py','tools/qualify_E1017_release.py']+['data/metadata/E1017_'+name+'_qualification.json' for name in ['fixed','formats','process']]
 io.write('data/metadata/E1017_release_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,runtime_files=r,actual_new52_interpretations=0,bindings={p:io.sha(p) for p in paths}));print('E1017 whole-reading/runtime/release checks PASS; actual52still uninterpreted.')
if __name__=='__main__':main()
