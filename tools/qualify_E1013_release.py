from pathlib import Path
import sys,copy,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1013_io as io
from tools.E1013_lifecycle import render,exact_return,runtime
from tools.E1013_owned_fixtures import config,positive
from tools.E1013_input_A import load as LA
from tools.E1013_input_B import load as LB
from tools.E1011_parser_A import parse
from tools.E1013_model_A import calculate
def main():
 q=io.read('data/metadata/E1013_qualification.json');assert q['status']=='PASS'
 for p,h in q['bindings'].items():assert io.sha(p)==h
 root=io.BASE+'/qualification/release_v1';io.local(root).mkdir(exist_ok=False);results=[]
 for name,times in [('uniform',[0,1,2]),('nonuniform',[0,1,100])]:
  c=config(root+'/'+name)
  for role in ['A','B']:
   records=[];body=('START\n0,0,'+str(times[0])+'\n1,1,'+str(times[1])+'\n2,2,'+str(times[2])+'\nBREAK\n').encode('ascii');parsed=parse(body);assert parsed['grammar'] is True
   for i in range(8):records.append(dict(ordinal=i,source_SHA256=hashlib.sha256(body).hexdigest(),source_bytes=len(body),parse=parsed))
   path=root+'/'+name+'/'+role+'_new_time_trajectory.jsonl';io.local(path).open('xb').write(b''.join(io.canonical(r) for r in records));c['inputs'][role]['trajectories']=dict(path=path,bytes=io.local(path).stat().st_size,SHA256=io.sha(path))
  p1,i1=LA(c['inputs']['A']);p2,i2=LB(c['inputs']['B']);assert p1==p2 and i1==i2;results.append((p1,i1));io.write(root+'/'+name+'/config.json',c)
 assert results[0]==results[1]
 checks=['nonuniform_preserved_field3_unused_in_coordinate_mapping']
 base=io.read(io.BASE+'/qualification/v1/process/0/audit.json');positive_model=calculate(*positive());yes=copy.deepcopy(base);yes['projection']={k:positive_model[k] for k in ['primary','secondary','optima']};yes['prediction_pass']=True;yes['secondary_prediction_pass']=True;yes['P1']='OWNED_POSITIVE';none=copy.deepcopy(base);none.update(P1='OWNED_UNSUPPORTED',projection=None,prediction_pass=None,secondary_prediction_pass=None)
 for name,a in [('negative',base),('positive',yes),('unsupported',none)]:
  raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode('ascii')),raw);io.local(root+'/'+name+'.txt').open('xb').write(raw)
  for bad in [dict(exit_code=1,output=raw.decode()),dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
   try:exact_return(bad,raw);raise AssertionError('bad return accepted')
   except ValueError:pass
  checks.append('original_reading_'+name)
 a=copy.deepcopy(base);a['P1']='X'*5000
 try:render(a);raise AssertionError('oversize view accepted')
 except ValueError:pass
 r=runtime();assert len(r)==2 and all(len(e['sha256'])==64 for e in r)
 paths=['tools/E1013_lifecycle.py','tools/qualify_E1013_release.py','data/metadata/E1013_qualification.json']
 io.write('data/metadata/E1013_release_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,runtime_files=r,aggregate_cap_and_original_return_controls=True,actual_source_geometry_measurements=0,bindings={p:io.sha(p) for p in paths}));print('E1013 release/reading/nonuniform-field3/runtime checks PASS; no actual geometry measured.')
if __name__=='__main__':main()
