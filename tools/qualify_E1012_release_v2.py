from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1012_io as io
from tools.E1012_lifecycle_v2 import render,exact_return,runtime
def main():
 q=io.read('data/metadata/E1012_qualification.json');assert q['status']=='PASS'
 for p,h in q['bindings'].items():assert io.sha(p)==h
 root=io.BASE+'/qualification/release_v2';io.local(root).mkdir(exist_ok=False);checks=[]
 for suffix in ['process/0','negative_pipeline','unsupported_pipeline','onevalue_pipeline']:
  a=io.read(io.BASE+'/qualification/v1/'+suffix+'/audit.json');raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode('ascii')),raw);io.local(root+'/'+suffix.replace('/','_')+'.txt').open('xb').write(raw)
  for bad in [dict(exit_code=1,output=raw.decode()),dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
   try:exact_return(bad,raw);raise AssertionError('incomplete/bad return accepted')
   except ValueError:pass
  checks.append(suffix)
 a=copy.deepcopy(a);a['P1']='X'*5000
 try:render(a);raise AssertionError('oversize aggregate accepted')
 except ValueError:pass
 r=runtime();assert len(r)==6 and all(len(e['sha256'])==64 for e in r);checks.append('runtime_fingerprints')
 paths=['tools/E1012_lifecycle_v2.py','tools/E1012_runtime_v2.py','tools/qualify_E1012_release_v2.py','data/metadata/E1012_qualification.json']
 io.write('data/metadata/E1012_release_qualification_v2.json',dict(utc=io.now(),status='PASS',checks=checks,aggregate_bound_and_original_return_rejections=True,runtime_files=r,actual_source_pixel_decodes=0,bindings={p:io.sha(p) for p in paths}));print('E1012 release/reading/runtime qualification PASS; actual source images remain unviewed/undecoded.')
if __name__=='__main__':main()
