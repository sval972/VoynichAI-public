from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1015_io as io
from tools.E1015_lifecycle import render,exact_return,runtime
def main():
 q=io.read('data/metadata/E1015_qualification.json');assert q['status']=='PASS'
 for p,h in q['bindings'].items():assert io.sha(p)==h
 root=io.BASE+'/qualification/release_v1';io.local(root).mkdir(exist_ok=False);base=io.read(io.BASE+'/qualification/v1/process/0/audit.json');checks=[]
 for name in ['positive','negative','unknown']:
  a=copy.deepcopy(base)
  if name=='negative':a['prediction_pass']=False;a['projection'].update(primary=False,selected_pairs=None,selected_directories=None,role=None,disjoint_from_old8=False)
  if name=='unknown':a.update(prediction_pass=None,projection=None,complete_selection_ledgers_identical=None,selection_digest_receipt_coherent=None)
  raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode('ascii')),raw);assert b'NOT_EXECUTED' in raw and b'CLOSED' in raw and b'owned_character' not in raw;io.local(root+'/'+name+'.txt').open('xb').write(raw)
  for bad in [dict(exit_code=1,output=raw.decode()),dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
   try:exact_return(bad,raw);raise RuntimeError('bad original return accepted')
   except ValueError:pass
  checks.append('reading_'+name)
 a=copy.deepcopy(base);a['P1']='X'*5000
 try:render(a);raise RuntimeError('oversize aggregate accepted')
 except ValueError:pass
 r=runtime();assert len(r)==2;paths=['tools/E1015_lifecycle.py','tools/qualify_E1015_release.py','data/metadata/E1015_qualification.json']
 io.write('data/metadata/E1015_release_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,runtime_files=r,actual_new_cohort_selections=0,new_payload_opens=0,later_model_predictions_not_tested=True,bindings={p:io.sha(p) for p in paths}));print('E1015 release/reading/runtime checks PASS; no actual new cohort selection or payload opening.')
if __name__=='__main__':main()
