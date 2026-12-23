from pathlib import Path
import sys,os,datetime,math
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E951_io as io
from tools.E951_headers import gate as H
from tools.E951_headers_reference import gate as J
from tools.E951_text_A import derive as A
from tools.E951_text_B import derive as B
from tools.E951_outline_A import project as OA
from tools.E951_outline_B import project as OB
from tools.E918_controller import pack
def review(root,raw):
 a=io.read(root+'/acquisition.json');assert a['URL']==io.URL and type(a['GET_attempts'])is int and a['GET_attempts']==1 and a['entity_path']==raw and type(a['success'])is bool and type(a['EOF'])is bool and type(a['pid'])is int and type(a['parent_pid'])is int and type(a['retained_entity_bytes'])is int
 times=[]
 for field in ['utc','finished_utc']:
  d=datetime.datetime.fromisoformat(a[field].replace('Z','+00:00'));assert d.tzinfo is not None and d.utcoffset()==datetime.timedelta(0);times.append(d)
 assert times[1]>=times[0]and type(a['seconds'])in [int,float]and math.isfinite(a['seconds'])and a['seconds']>=0
 if a['metadata_gates']is not None:
  p=io.read(root+'/response_headers.json');assert a['metadata_gates']==dict(producer=H(p),reference=J(p))
 if a['success']:
  g=a['metadata_gates'];assert a['stage']=='PDF_ENTITY_READY'and a['EOF']and g['producer']==g['reference']and g['producer']['eligible']and io.local(raw).is_file()and io.local(raw).stat().st_size==a['entity_bytes']==a['retained_entity_bytes']<=io.CAP and io.sha(raw)==a['stream_SHA256']==a['retained_entity_SHA256'];n=g['reference']['declared_length'];assert n is None or n==a['entity_bytes']
 else:assert a['stage']!='PDF_ENTITY_READY'and a['retained_entity_bytes']==(io.local(raw).stat().st_size if io.local(raw).exists()else 0)and a['retained_entity_SHA256']==(io.sha(raw)if io.local(raw).exists()else None)
 return a
def stdio(t):
 assert t['child_ended']
 for key in ['stdout','stderr']:
  v=t[key+'_raw'];assert io.sha(v['path'])==v['sha256']and io.local(v['path']).stat().st_size==v['bytes']
def run(root,raw,out,dest,synthetic=False,fault_role='',fault_kind=''):
 if synthetic:assert all(io.local(x).is_relative_to(R/(io.BASE+'/qualification'))for x in [root,raw,out,dest])
 else:io.permit();assert root==io.BASE+'/run/request'and raw==io.RAW and out==io.BASE+'/run/PDF'and dest==io.BASE+'/independent_audit.json'and not fault_role
 io.local(out).mkdir(exist_ok=False);a=review(root,raw);h=io.sha(raw)if io.local(raw).exists()else None;actors=[];values=[];metadata=None;pred=None;P0='PASS_SCOPED_PROVENANCE';P1=a['stage']
 if P1=='NOT_READY_HEADER_DISAGREEMENT':P0='NOT_READY_TECHNICAL_GATE'
 if a['success']:
  for role in ['A','B']:
   folder=out+'/'+role;stem=out+'/'+role;target=folder+'/result.json';cmd=[io.BUNDLED,'-I','-B','-X','utf8','tools/E951_PDF_worker.py',role,raw,folder];limit=30
   if role==fault_role:
    assert synthetic and fault_kind in ['failure','missing','deadline'];cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E951_control_worker.py',fault_kind];limit=.1 if fault_kind=='deadline'else 30
   t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);stdio(t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'))
   if t['returncode']or t['timeout']or not io.local(target).exists():break
   v=io.read(target);assert v['role']==role and v['pid']==t['child_pid']and v['parent_pid']==t['parent_pid']and v['source_SHA256']==h
   for path in v['children']:
    child=io.read(path);stdio(child);assert child['parent_pid']==v['pid']
   if v['status']=='PARTIAL_REQUIRED_PDF_SUBPROCESS':break
   assert v['status']in ['COMPLETE','SOURCE_CONTRACT_REFUSAL']
   if v['status']=='COMPLETE':
    count=v['page_count'];assert type(count)is int and 1<=count<=6 and v['physical_pages']==list(range(1,count+1))and len(v['retained_page_texts'])==count
    texts=[]
    for i,row in enumerate(v['retained_page_texts'],1):
     assert row['PDF_page']==i and row['path']==folder+'/text/p'+str(i)+'.txt'and io.sha(row['path'])==row['sha256']
     text=io.local(row['path']).read_bytes().decode('utf8','strict');assert len(text)==row['scalars'];texts.append(text)
    r=io.read(io.REG);expected=dict(identity=(A if role=='A'else B)(texts[0],r['target_title'],r['target_author_literals']),outline=(OA if role=='A'else OB)(texts))
    assert v['result']==expected
   values.append(v)
  if len(values)!=2:P0='PARTIAL_REQUIRED_PDF_ACTOR';P1='UNASSESSED'
  else:
   x,y=values
   if x['status']!=y['status']:P0='NOT_READY_TECHNICAL_GATE';P1='EXTRACTOR_DISAGREEMENT'
   elif x['status']=='SOURCE_CONTRACT_REFUSAL':P1='NOT_READY_PDF_SOURCE_CONTRACT'
   else:
    left={k:x[k]for k in ['page_count','encrypted']};right={k:y[k]for k in left};ix=x['result']['identity'];iy=y['result']['identity'];ox=x['result']['outline'];oy=y['result']['outline']
    fields=['comparable_keys','candidate_indices','selected_key','selected_occurrence_index','prediction_pass','P1']
    if left!=right or ix['ready']!=iy['ready']or ix['features']!=iy['features']or any(ox[k]!=oy[k]for k in fields):P0='NOT_READY_TECHNICAL_GATE';P1='EXTRACTOR_DISAGREEMENT'
    else:
     metadata=dict(page_count=x['page_count'],encrypted=x['encrypted'],extractor_versions=[dict(role=v['role'],**v['result'])for v in values],selected_outline_key=ox['selected_key'],shared_document_not_independent_historical_authentication=True)
     if not ix['ready']:P1='NOT_READY_TEXT_PREFIX'
     else:
      pred=ix['features']['prediction_pass']and ox['prediction_pass'];P1='SCOPED_IDENTITY_AND_OUTLINE_POINTER_ONLY'if pred else'ASSESSED_LITERAL_OR_HEADING_PREDICTION_FALSE'

 assert (io.sha(raw)if io.local(raw).exists()else None)==h
 bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R))for folder in [root,out]for p in io.local(folder).rglob('*')if p.is_file()}
 if h is not None:bindings[raw]=h
 if not synthetic:
  bindings.update(io.read(io.FREEZE)['bindings'])
  for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/run/request_actor_terminal.json']:bindings[p]=io.sha(p)
 value=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('metadata',metadata),('acquisition_summary',dict(GET_attempts=a['GET_attempts'],stage=a['stage'],success=a['success'],retained_entity_bytes=a['retained_entity_bytes'],metadata_gates=a['metadata_gates'])),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors)),('limitations',dict(text_layer_not_visual_ink_or_layout_fidelity=True,title_names_not_authorship_edition_DOI_authentication=True,no_annotation_GT_TRAIN_or_native_admission=True))])
 io.write(dest,value);assert io.read(dest)==value;return value
def request_partial(root,raw,dest,t):
 bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in io.local(root).rglob('*')if p.is_file()}
 if io.local(raw).exists():bindings[raw]=io.sha(raw)
 v=dict(utc=io.now(),P0='PARTIAL_REQUIRED_REQUEST_ACTOR',P1='UNASSESSED',prediction_pass=None,metadata=None,actors=[],acquisition_summary=None,bindings=bindings,all_owned_children_ended=t['child_ended']);io.write(dest,v);assert io.read(dest)==v;return v
def actual():
 io.permit();io.local(io.BASE+'/run').mkdir(exist_ok=False);cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E951_request.py'];t=io.owned(cmd,io.BASE+'/run/request_actor',40);io.write(io.BASE+'/run/request_actor_terminal.json',t);stdio(t)
 if t['returncode']or t['timeout']or not io.local(io.BASE+'/run/request/acquisition.json').exists():request_partial(io.BASE+'/run',io.RAW,io.BASE+'/independent_audit.json',t);return
 a=review(io.BASE+'/run/request',io.RAW);assert a['pid']==t['child_pid']and a['parent_pid']==os.getpid()and t['command']==cmd
 run(io.BASE+'/run/request',io.RAW,io.BASE+'/run/PDF',io.BASE+'/independent_audit.json');print('E951 sole PDF request and conditional identity/outline text audit retained; no values displayed.')
if __name__=='__main__':
 if len(sys.argv)==1:actual()
 else:run(*sys.argv[1:],synthetic=True)
