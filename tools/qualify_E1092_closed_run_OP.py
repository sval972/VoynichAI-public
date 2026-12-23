from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1092_io as io
from tools.E1092_closed_run_contract import check
io.guard('OP_E1092_qualification_v1');assert io.read('data/metadata/E1092_qualification.json')['status']=='PASS'
folder=io.BASE+'/qualification/controls/0';out=folder+'/run';actors=[];witnesses=[]
for role in ['A','B']:
    p=out+'/'+role+'.json';v=io.read(p);assert v['status']=='COMPLETE'
    actors.append(dict(role=role,result=p,terminal=out+'/'+role+'_terminal.json',success=True));witnesses.append(dict(reader=role,**v['projection']))
paths=[folder+'/config.json',folder+'/owned.pdf']+[p.relative_to(R).as_posix() for p in io.owned(out).rglob('*') if p.is_file()]
a=dict(P0='PASS_SCOPED_PROVENANCE',all_owned_children_ended=True,source_identity_after=True,usable=True,page_count=3,witnesses=witnesses,actors=actors,bindings={p:io.sha(p) for p in paths})
g=dict(worker_returncode=0,stop_reason=None,storage_events=[],script='tools/run_E1092_final_OP.py',worker_pid=io.read(actors[0]['terminal'])['parent_pid'])
checks=0
def expect(a,g,count,want):
    global checks
    try:got=check(a,g,count)
    except Exception:got=False
    assert got is want;checks+=1
expect(a,g,3,True)
for key,value in [('worker_returncode',True),('worker_returncode',2),('worker_pid',True),('worker_pid',g['worker_pid']+1),('stop_reason','STOP'),('storage_events',['STOP']),('script','tools/OTHER.py')]:
    z=copy.deepcopy(g);z[key]=value;expect(a,z,3,False)
for key,value in [('P0','PARTIAL_REQUIRED_ACTOR'),('all_owned_children_ended',1),('source_identity_after',1),('usable',1),('page_count',2),('witnesses',None),('actors',list(reversed(actors)))]:
    z=copy.deepcopy(a);z[key]=value;expect(z,g,3,False)
for index in [0,1]:
    z=copy.deepcopy(a);z['actors'][index]['success']=1;expect(z,g,3,False)
    z=copy.deepcopy(a);z['witnesses'][index]['text']+='GUESSED';expect(z,g,3,False)
    z=copy.deepcopy(a);z['witnesses'][index]['physical_PDF_page']=2;expect(z,g,3,False)
z=copy.deepcopy(a);z['bindings'][paths[0]]='0'*64;expect(z,g,3,False)
expect(a,g,True,False);expect(a,g,4,False)
pins=['tools/E1092_closed_run_contract.py','tools/qualify_E1092_closed_run_OP.py','tools/E1092_driver.py','tools/E1092_io.py','data/metadata/E1092_qualification.json',io.OWNED_MANIFEST]
io.write('data/metadata/E1092_closed_run_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,source_PDF_APIs=0,owned_existing_records_only=True,bindings={p:io.sha(p) for p in pins}))
print('E1092 complete process/ledger/witness closure contract PASS',checks,'checks; zero source APIs.')
