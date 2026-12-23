from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E943_io as io
from tools.E943_outline_A import project as A
from tools.E943_outline_B import project as B
from tools.E918_controller import pack
def stdio(t):
 assert t['child_ended']
 for key in ['stdout','stderr']:
  v=t[key+'_raw'];assert io.sha(v['path'])==v['sha256']and io.local(v['path']).stat().st_size==v['bytes']
def run(source,out,dest,synthetic=False,fault_role='',fault_kind=''):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out,dest])
 else:io.permit();assert source==io.read(io.REG)['source_path']and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json'and not fault_role
 io.local(out).mkdir(exist_ok=False);before=io.sha(source);actors=[];values=[];metadata=None;pred=None;P0='PASS_SCOPED_PROVENANCE';P1='UNASSESSED'
 for role in ['A','B']:
  folder=out+'/'+role;stem=folder;target=folder+'/result.json';cmd=[io.BUNDLED,'-I','-B','-X','utf8','tools/E943_worker.py',role,source,folder];limit=30
  if role==fault_role:
   assert synthetic and fault_kind in ['failure','missing','deadline'];cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E943_control_worker.py',fault_kind];limit=.1 if fault_kind=='deadline'else 30
  t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);stdio(t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'))
  if t['returncode']or t['timeout']or not io.local(target).is_file():break
  v=io.read(target);assert v['role']==role and v['pid']==t['child_pid']and v['parent_pid']==t['parent_pid']and v['source_SHA256']==before and v['status']in ['COMPLETE','SOURCE_CONTRACT_REFUSAL']
  if v['status']=='COMPLETE':
   assert v['page_count']==5 and len(v['retained_page_texts'])==5;texts=[]
   for i,row in enumerate(v['retained_page_texts'],1):
    assert row['PDF_page']==i and row['path']==folder+'/text/p'+str(i)+'.txt'and io.sha(row['path'])==row['sha256'];text=io.local(row['path']).read_bytes().decode('utf8','strict');assert len(text)==row['scalars'];texts.append(text)
   assert v['result']==(A if role=='A'else B)(texts)
  values.append(v)
 if len(values)!=2:P0='PARTIAL_REQUIRED_OUTLINE_ACTOR'
 elif values[0]['status']!=values[1]['status']:P0='NOT_READY_TECHNICAL_GATE';P1='EXTRACTOR_DISAGREEMENT'
 elif values[0]['status']=='SOURCE_CONTRACT_REFUSAL':P1='NOT_READY_PDF_OR_TEXT_CONTRACT'
 else:
  x,y=[v['result']for v in values];fields=['comparable_keys','candidate_indices','selected_key','selected_occurrence_index','prediction_pass','P1']
  if any(x[k]!=y[k]for k in fields):P0='NOT_READY_TECHNICAL_GATE';P1='EXTRACTOR_DISAGREEMENT'
  else:metadata=dict(extractor_outlines=[dict(role=v['role'],**v['result'])for v in values],selected_key=x['selected_key'],same_PDF_not_independent_documentary_witnesses=True);pred=x['prediction_pass'];P1=x['P1']
 assert io.sha(source)==before
 bindings={source:before};bindings.update({p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in io.local(out).rglob('*')if p.is_file()})
 if not synthetic:
  bindings.update(io.read(io.FREEZE)['bindings'])
  for p in [io.FREEZE,io.BASE+'/launch_permit.json']:bindings[p]=io.sha(p)
 v=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('metadata',metadata),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(row['terminal'])['child_ended']for row in actors)),('physical_PDF_pages',[1,2,3,4,5]),('heading_pointer_only_no_annotation_GT_TRAIN_or_native_admission',True)])
 io.write(dest,v);assert io.read(dest)==v;return v
if __name__=='__main__':run(io.read(io.REG)['source_path'],io.BASE+'/run',io.BASE+'/independent_audit.json');print('E943 original local heading-only audit retained, no body values displayed.')
