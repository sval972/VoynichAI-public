from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1016_io as io
from tools.E1016_lifecycle import render,exact_return,runtime
def main():
 for name in ['native','integrity','process']:
  q=io.read('data/metadata/E1016_'+name+'_qualification.json');assert q['status']=='PASS'
  for p,h in q['bindings'].items():assert io.sha(p)==h
 root=io.BASE+'/qualification/release_v1';io.local(root).mkdir(exist_ok=False);base=io.read(io.BASE+'/qualification/process_v1/0/audit.json');checks=[]
 for name in ['positive','negative','unknown']:
  a=copy.deepcopy(base)
  if name=='negative':a['prediction_pass']=False;a['projection']['primary']=False;a['P1']='OWNED_MEASURED_NEGATIVE'
  if name=='unknown':a.update(prediction_pass=None,projection=None,complete_member_manifests_identical=None,all_full_member_files_identical=None,P1='OWNED_UNKNOWN')
  raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode('ascii')),raw);assert b'NOT TESTED' in raw and b'owned_character' not in raw and b'OPAQUE' not in raw;io.local(root+'/'+name+'.txt').open('xb').write(raw)
  for bad in [dict(exit_code=1,output=raw.decode()),dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
   try:exact_return(bad,raw);raise RuntimeError('bad original return accepted')
   except ValueError:pass
  checks.append('original_return_'+name)
 a=copy.deepcopy(base);a['P1']='X'*5000
 try:render(a);raise RuntimeError('oversize aggregate accepted')
 except ValueError:pass
 r=runtime();assert len(r)==3 and r[-1]['sha256']==io.read('data/metadata/E1016_native_qualification.json')['native_executable']['SHA256'];paths=['tools/E1016_lifecycle.py','tools/qualify_E1016_release.py']+['data/metadata/E1016_'+name+'_qualification.json' for name in ['native','integrity','process']]
 io.write('data/metadata/E1016_release_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,runtime_files=r,actual_new_payload_opens=0,later_model_predictions_not_tested=True,bindings={p:io.sha(p) for p in paths}));print('E1016 reading/runtime/release qualification PASS; actual104members unopened.')
if __name__=='__main__':main()
