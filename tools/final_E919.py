from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
from tools.E919_claims import inventory as A
from tools.E919_claims_reference import inventory as B
from tools.E918_controller import pack
def evaluate(stage,rows):
 if stage.startswith('PARTIAL_'):return dict(P0='PARTIAL_REQUIRED_STAGE',P1='UNASSESSED',prediction_pass=None,analysis=None)
 if stage!='READY_FIXED_VIEWS':return dict(P0='PASS_SCOPED_PROVENANCE',P1=stage,prediction_pass=None,analysis=None)
 try:a=A(rows);b=B(rows)
 except(ValueError,TypeError,KeyError,UnicodeError):return dict(P0='PASS_SCOPED_PROVENANCE',P1='NOT_READY_OBSERVATION_CONTRACT',prediction_pass=None,analysis=None)
 if a!=b:return dict(P0='NOT_READY_INDEPENDENT_DISAGREEMENT',P1='UNASSESSED',prediction_pass=None,analysis=None)
 if not a['complete_window']:return dict(P0='PARTIAL_READING_WINDOW',P1='UNASSESSED',prediction_pass=None,analysis=a)
 return dict(P0='PASS_SCOPED_PROVENANCE',P1='EXPLICIT_ANNOTATION_DEFINITION_GROUNDED'if a['prediction_pass']else'NO_QUALIFYING_DEFINITION_IN_FIXED_WINDOW',prediction_pass=a['prediction_pass'],analysis=a)
def write_final(stage,rows,bindings,dest):
 r=evaluate(stage,rows)
 pairs=[('utc',io.now()),('P0',r['P0']),('P1',r['P1']),('prediction_pass',r['prediction_pass']),('analysis',r['analysis']),
 ('limitations',dict(human_visual_semantics_not_independently_certified=True,annotation_claim_not_pixel_truth=True)),('bindings',bindings),('all_owned_children_ended',True)]
 value=pack(pairs);io.write(dest,value);assert io.read(dest)==value;return value
def actual():
 io.permit();io.guard('OP_E919_pre_view_v1');a=io.read(io.BASE+'/independent_pre_view_audit.json')
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 rows=[];bindings=dict(io.read(io.FREEZE)['bindings']);bindings.update(a['bindings']);bindings[io.BASE+'/independent_pre_view_audit.json']=io.sha(io.BASE+'/independent_pre_view_audit.json')
 if a['ready']:
  stopped=False
  for n in range(1,5):
   ip=io.BASE+'/reading/'+str(n)+'_intent.json';rp=io.BASE+'/reading/'+str(n)+'_return.json'
   if not io.local(ip).exists():stopped=True;assert not io.local(rp).exists();continue
   assert not stopped;i=io.read(ip);v=io.read(rp);assert v['intent_SHA256']==io.sha(ip)and i['pre_view_SHA256']==io.sha(io.BASE+'/independent_pre_view_audit.json')and v['input_SHA256']==io.sha(v['input_path'])
   assert i['PDF_page']==n and i['frame']==a['pages'][n-1]['path']and i['frame_SHA256']==v['frame_SHA256']==a['pages'][n-1]['sha256']
   assert v['observation']==io.read(v['input_path']);rows.append(v['observation'])
   if v['observation']['view_status']!='COMPLETE':stopped=True
  actual_intents=sorted(p.name for p in io.local(io.BASE+'/reading').glob('*_intent.json'))if io.local(io.BASE+'/reading').exists()else[]
  assert actual_intents==[str(n)+'_intent.json'for n in range(1,len(rows)+1)]
 for p in io.local(io.BASE).rglob('*'):
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 write_final(a['state'],rows,bindings,io.BASE+'/independent_audit.json')
 print('E919 original independent final retained; source/private header/error not displayed.')
if __name__=='__main__':
 if len(sys.argv)==1:actual()
 else:
  src,dest=sys.argv[1:];assert io.local(src).is_relative_to(R/(io.BASE+'/qualification'))and io.local(dest).is_relative_to(R/(io.BASE+'/qualification'))
  p=io.read(src);write_final(p['stage'],p['rows'],{src:io.sha(src)},dest)
