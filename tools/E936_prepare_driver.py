from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
from tools.E918_controller import pack
def run(case_path,out,dest,mode='actual',fault_role='',fault_kind=''):
 if mode=='actual':io.permit();assert case_path=='data/metadata/E936_actual_pixel_case.json'and out==io.BASE+'/pixels'and dest==io.BASE+'/pre_view_audit.json'and not fault_role
 else:assert mode=='qualification'and all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [case_path,out,dest])
 io.local(out).mkdir(exist_ok=False);c=io.read(case_path);case_sha=io.sha(case_path);actors=[];values=[];result=None
 assert c['view_path']==out+'/crop.png'
 for role in ['A','B']:
  target=out+'/'+role+'.json';stem=out+'/'+role;limit=60
  command=[io.BUNDLE,'-I','-B','-X','utf8','tools/E936_pixel_worker.py',role,case_path,target,mode]
  if role==fault_role:
   assert mode=='qualification'and fault_kind in ['failure','missing','deadline'];command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E936_control_worker.py',fault_kind];limit=.1 if fault_kind=='deadline'else 60
  t=io.owned(command,stem,limit);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,terminal=stem+'_terminal.json',result=target))
  if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
  v=io.read(target);assert v['role']==role and v['pid']==t['child_pid']and v['parent_pid']==t['parent_pid']and v['case_SHA256']==case_sha;values.append(v)
  if v['status']!='COMPLETE':break
 if len(values)!=2:
  if values and values[-1]['status']=='REFUSED':P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_PIXEL_CONTRACT'
  else:P0='PARTIAL_REQUIRED_PIXEL_ACTOR';P1='UNASSESSED'
  ready=False
 elif values[0]['result']!=values[1]['result']:P0='NOT_READY_TECHNICAL_GATE';P1='PIXEL_DISAGREEMENT';ready=False
 else:result=values[0]['result'];P0='PASS_SCOPED_PROVENANCE';P1='EXACT_OLD_EXTENT_PIXELS_VERIFIED_ONLY';ready=True
 assert io.sha(case_path)==case_sha and io.sha(c['source'])==c['source_SHA256']
 bindings={case_path:case_sha,c['source']:c['source_SHA256']}
 if mode=='actual':bindings.update(io.read(io.FREEZE)['bindings']);bindings[io.FREEZE]=io.sha(io.FREEZE);bindings[io.BASE+'/launch_permit.json']=io.sha(io.BASE+'/launch_permit.json')
 for p in io.local(out).iterdir():
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 value=pack([('utc',io.now()),('P0',P0),('P1',P1),('ready_for_registered_one_view',ready),('pixels',result),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors)),('views',0),('physical_foliation','NOT_VERIFIED'),('leaf_boundary','NOT_VERIFIED'),('known_development_extent_not_fresh_confirmation',True)])
 io.write(dest,value);assert io.read(dest)==value;return value
if __name__=='__main__':
 if len(sys.argv)==1:run('data/metadata/E936_actual_pixel_case.json',io.BASE+'/pixels',io.BASE+'/pre_view_audit.json');print('E936pre-view pixel audit retained; no image displayed.')
 else:run(*sys.argv[1:]);print('E936owned pre-view full-driver entry retained.')
