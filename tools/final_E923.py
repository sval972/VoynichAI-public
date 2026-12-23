from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E923_io as io
from tools.E923_claims import check as A
from tools.E923_claims_reference import check as B
from tools.E918_controller import pack
def evaluate(stage,window,claims):
 if stage.startswith('PARTIAL_'):return dict(P0='PARTIAL_REQUIRED_STAGE',P1='UNASSESSED',prediction_pass=None,secondary_TRAIN_prediction_pass=None,analysis=None)
 if stage=='NOT_READY_METADATA_DISAGREEMENT':return dict(P0='NOT_READY_TECHNICAL_GATE',P1=stage,prediction_pass=None,secondary_TRAIN_prediction_pass=None,analysis=None)
 if stage!='HTML_METADATA_READY':return dict(P0='PASS_SCOPED_PROVENANCE',P1=stage,prediction_pass=None,secondary_TRAIN_prediction_pass=None,analysis=None)
 try:a=A(claims,window);b=B(claims,window)
 except(ValueError,TypeError,KeyError,UnicodeError):return dict(P0='PASS_SCOPED_PROVENANCE',P1='NOT_READY_CLAIM_CONTRACT',prediction_pass=None,secondary_TRAIN_prediction_pass=None,analysis=None)
 if a!=b:return dict(P0='NOT_READY_TECHNICAL_GATE',P1='NOT_READY_CLAIM_DISAGREEMENT',prediction_pass=None,secondary_TRAIN_prediction_pass=None,analysis=None)
 return dict(P0='PASS_SCOPED_PROVENANCE',P1='EXPLICIT_SELECTED_GT_DEFINITION'if a['prediction_pass']else'NO_QUALIFYING_SELECTED_GT_DEFINITION_IN_WINDOW',prediction_pass=a['prediction_pass'],secondary_TRAIN_prediction_pass=a['secondary_TRAIN_prediction_pass'],analysis=a)
def save(a,claims,bindings,dest):
 r=evaluate(a['stage'],a['metadata']['text_window']if a['metadata']else'',claims)
 value=pack([('utc',io.now())]+[(k,r[k])for k in ['P0','P1','prediction_pass','secondary_TRAIN_prediction_pass','analysis']]+[('source_stage',a['stage']),('acquisition_summary',a.get('acquisition_summary')),('limitations',dict(human_semantics_not_independently_certified=True,HTTP_not_authenticated=True,header_declaration_not_actual_format=True,not_GT_quality_or_TRAIN_admission=True)),('bindings',bindings),('all_owned_children_ended',a['all_owned_children_ended'])])
 io.write(dest,value);assert io.read(dest)==value;return value
def actual():
 io.permit();io.guard('OP_E923_pre_read_v1');io.guard('OP_E923_reading_return_v1');a=io.read(io.BASE+'/pre_read_audit.json');i=io.read(io.BASE+'/reading/intent.json');v=io.read(io.BASE+'/reading/return.json')
 assert a['all_owned_children_ended']and i['audit_SHA256']==io.sha(io.BASE+'/pre_read_audit.json')and v['status']=='COMPLETE_WINDOW'and v['intent_SHA256']==io.sha(io.BASE+'/reading/intent.json')and i['projection_SHA256']==io.sha(io.BASE+'/reading/projection.txt')
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 bindings=dict(io.read(io.FREEZE)['bindings']);bindings.update(a['bindings'])
 for p in io.local(io.BASE).rglob('*'):
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 claims=io.read(io.BASE+'/claims.json')if a['metadata']else None
 save(a,claims,bindings,io.BASE+'/independent_audit.json');print('E923 original final write and strict reread complete; no source content displayed.')
if __name__=='__main__':
 if len(sys.argv)==1:actual()
 else:
  src,dest=sys.argv[1:];assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [src,dest]);p=io.read(src);save(io.read(p['audit']),p['claims'],{src:io.sha(src),p['audit']:io.sha(p['audit'])},dest)
