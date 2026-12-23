from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E929_io as io
from tools.E844_io import owned,WORKER
from tools.E929_claims_reference import check
from tools.E918_controller import pack
def run(audit,claims,out,dest,synthetic=False,owner=owned):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [audit,claims,out,dest])
 else:
  io.permit();io.guard('OP_E929_window_v1');io.guard('OP_E929_reading_return_v1')
  assert audit==io.BASE+'/window_audit.json'and claims==io.BASE+'/claims.json'and out==io.BASE+'/claims_run'and dest==io.BASE+'/independent_audit.json'
  i=io.read(io.BASE+'/reading/intent.json');v=io.read(io.BASE+'/reading/return.json')
  assert v['status']=='COMPLETE_WINDOW'and v['intent_SHA256']==io.sha(io.BASE+'/reading/intent.json')and i['audit_SHA256']==io.sha(audit)and i['projection_SHA256']==io.sha(io.BASE+'/reading/projection.txt')
 a=io.read(audit)
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 assert a['all_owned_children_ended'];ah=io.sha(audit);ch=io.sha(claims);io.local(out).mkdir(exist_ok=False);actors=[];outputs=[];analysis=None
 if a['P0'].startswith('PARTIAL_'):P0='PARTIAL_REQUIRED_RETENTION_ACTOR';P1='UNASSESSED';pred=None;train=None
 elif a['P0']!='PASS_SCOPED_PROVENANCE':P0='NOT_READY_TECHNICAL_GATE';P1='WINDOW_DISAGREEMENT';pred=None;train=None
 else:
  proj=a['projection'];wf=out+'/window.json';io.write(wf,dict(window=proj['window']if proj else'',tool_raised=proj['tool_raised']if proj else True))
  for role in ['producer','reference']:
   target=out+'/'+role+'.json';stem=out+'/'+role;t=owner([WORKER,'-I','-S','-B','-X','utf8','tools/E929_claim_worker.py',role,claims,wf,target],stem,20)
   io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'))
   if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
   outputs.append(io.read(target))
  if len(outputs)!=2:P0='PARTIAL_REQUIRED_RETENTION_ACTOR';P1='UNASSESSED';pred=None;train=None
  else:
   x,y=outputs;assert x['role']=='producer'and y['role']=='reference'and x['claims_SHA256']==y['claims_SHA256']==ch and x['window_SHA256']==y['window_SHA256']==io.sha(wf)
   if x['status']!=y['status']or x['result']!=y['result']:P0='NOT_READY_TECHNICAL_GATE';P1='CLAIM_DISAGREEMENT';pred=None;train=None
   elif x['result']is None:P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_CLAIM_CONTRACT';pred=None;train=None
   else:
    w=io.read(wf);assert x['result']==check(io.read(claims),w['window'],w['tool_raised']);analysis=x['result'];P0='PASS_SCOPED_PROVENANCE';P1=analysis['P1'];pred=analysis['prediction_pass'];train=analysis['secondary_TRAIN_prediction_pass']
   if proj is None:P1='NOT_READY_WINDOW_CONTRACT';pred=None;train=None
 assert io.sha(audit)==ah and io.sha(claims)==ch
 bindings=dict(a['bindings']);bindings.update({audit:ah,claims:ch})
 if not synthetic:
  for p in [io.BASE+'/reading/intent.json',io.BASE+'/reading/return.json',io.BASE+'/reading/projection.txt']:bindings[p]=io.sha(p)
 for p in io.local(out).iterdir():
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 value=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('secondary_TRAIN_prediction_pass',train),('analysis',analysis),('source_window_stage',a['P1']),('window_audit_SHA256',ah),('actors',actors),('bindings',bindings),
  ('all_owned_children_ended',a['all_owned_children_ended']and all(io.read(x['terminal'])['child_ended']for x in actors)),('limitations',dict(human_semantics_not_independently_certified=True,study_TRAIN_not_provider_admission=True,managed_return_not_raw_publisher_bytes_or_independent_witness=True,original_benchmark_record_not_authenticated_paper_edition=True))])
 io.write(dest,value);assert io.read(dest)==value;return value
if __name__=='__main__':
 if len(sys.argv)==1:
  run(io.BASE+'/window_audit.json',io.BASE+'/claims.json',io.BASE+'/claims_run',io.BASE+'/independent_audit.json');print('E929 original complete final assembly/strict reread retained; no source text displayed.')
 else:run(*sys.argv[1:],synthetic=True)
