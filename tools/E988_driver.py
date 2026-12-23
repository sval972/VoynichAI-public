from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E988_io as io
from tools.E988_private import snapshot,coordinates_equal
from tools.E918_controller import pack
def run(source,out,dest,synthetic=False,owner=io.owned):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out,dest])
 else:io.permit();assert source==io.SOURCE and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json'and owner is io.owned
 io.local(out).mkdir(exist_ok=False);before=io.sha(source);spec=io.read(source);actors=[];values=[]
 for role in ['producer','reference']:
  stem=out+'/'+role;target=stem+'.json';t=owner([io.WORKER,'-I','-S','-B','-X','utf8','tools/E988_worker.py',role,source,target],stem,420);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'));assert t['child_ended']
  for label in ['stdout','stderr']:
   raw=t[label+'_raw'];assert io.sha(raw['path'])==raw['sha256']and io.local(raw['path']).stat().st_size==raw['bytes']
  if t['returncode']or t['timeout']or not io.local(target).exists():break
  v=io.read(target);assert v['role']==role and v['raw_SHA256']==before and v['pid']==t['child_pid']and v['parent_pid']==t['parent_pid'];values.append(v)
 assert io.sha(source)==before;projection=None;pred=None;P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_CONTRACT';coordinate_agreement=None
 local=snapshot(spec)
 for actor in actors:
  diagnostic=actor['result'].removesuffix('.json')+'_diagnostics.json'
  if io.local(diagnostic).is_file():
   for p,v in io.read(diagnostic)['local_numerical_artifacts'].items():assert p in local and local[p]==v['sha256']and io.local(p).stat().st_size==v['bytes']
 if len(values)!=2:P0='PARTIAL_REQUIRED_METADATA_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 else:
  projection=values[0]['projection']
  if projection is not None:
   assert values[0]['status']=='COMPLETE';pred=projection['prediction_pass'];P1=projection['P1']
   if projection['certificate']['status']=='COMPLETE':
    coordinate_agreement=coordinates_equal(spec['private_root'])
    if coordinate_agreement is not True:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED';projection=pred=None
  else:assert values[0]['status']=='CONTRACT_REFUSAL'
 bindings={source:before};bindings.update({p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in io.local(out).iterdir()if p.is_file()})
 if not synthetic:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json']})
 v=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('projection',projection),('actors',actors),('bindings',bindings),('local_numerical_bindings',local),('complete_coordinate_bytes_compared_identical',coordinate_agreement),('all_owned_children_ended',all(io.read(a['terminal'])['child_ended']for a in actors)),('no_representative_path_source_text_display_or_native_input',True)]);io.write(dest,v);assert io.read(dest)==v;return v
if __name__=='__main__':run(*sys.argv[1:],synthetic=True)
