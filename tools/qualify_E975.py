from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E975_io as io
from tools.E975_redirect_A import inspect_problem as A
from tools.E975_redirect_B import inspect_problem as B
from tools.E975_qualification_helpers import problem,inputs,fresh
from tools.E975_driver import run
from tools.E918_controller import pack
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def test(name,value,want=None,bad=False):
 out=[]
 for f in [A,B]:
  try:out.append(f(copy.deepcopy(value)))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):out.append(None)
 assert out[0]==out[1],name
 if bad:assert out[0]is None,name
 else:assert out[0]is not None and out[0]['prediction_pass']is want,name
 cases.append(dict(name=name,expected='REFUSED'if bad else want));return out[0]
p=test('full owned matrix',problem(),True);assert p['case_count']==p['passed_cases']==40
v=problem();v['variant']='allowing-canary';p=test('allowing canary rejected',v,False);assert p['case_count']==40 and p['passed_cases']==20
for name,field,value in [('narrow client','clients',['E973']),('narrow method','methods',['HEAD']),('narrow status','redirect_codes',[302]),('narrow policy','policies',['deny'])]:
 v=problem();v[field]=value;p=test(name,v,False);assert p['passed_cases']==p['case_count']and not p['full_registered_matrix']
for name,edit in [('missing root',lambda p:p.pop('methods')),('extra root',lambda p:p.update(extra=True)),('wrong version',lambda p:p.update(version='wrong')),('bad variant',lambda p:p.update(variant='unregistered')),('bool variant',lambda p:p.update(variant=True)),('empty clients',lambda p:p.update(clients=[])),('clients type',lambda p:p.update(clients=False)),('unknown client',lambda p:p.update(clients=['E967'])),('unknown module',lambda p:p.update(clients=['os'])),('duplicate clients',lambda p:p.update(clients=['E969','E969'])),('empty methods',lambda p:p.update(methods=[])),('POST',lambda p:p.update(methods=['POST'])),('bool method',lambda p:p.update(methods=[True])),('duplicate method',lambda p:p.update(methods=['GET','GET'])),('empty statuses',lambda p:p.update(redirect_codes=[])),('unsupported status',lambda p:p.update(redirect_codes=[304])),('float status',lambda p:p.update(redirect_codes=[302.0])),('bool status',lambda p:p.update(redirect_codes=[True])),('duplicate status',lambda p:p.update(redirect_codes=[302,302])),('empty policies',lambda p:p.update(policies=[])),('unknown policy',lambda p:p.update(policies=['allow'])),('duplicate policy',lambda p:p.update(policies=['deny','deny']))]:
 v=problem();edit(v);test(name,v,bad=True)
full=[]
for kind,want in [('positive',True),('negative',False),('refusal',None),('narrow',False)]:
 stem=root+'/full_'+kind;c,source,out,dest=inputs(stem,kind);fresh(c,stem+'/outer');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];full.append(kind)
partial=[]
for role in ['producer','reference']:
 for kind,code,limit in [('failure','raise SystemExit(7)',20),('missing','pass',20),('deadline','import time;time.sleep(10)',.1)]:
  stem=root+'/partial_'+role+'_'+kind;c,source,out,dest=inputs(stem)
  def owner(command,stem,timeout):return io.owned([io.WORKER,'-I','-S','-B','-c',code],stem,limit)if command[7]==role else io.owned(command,stem,timeout)
  a=run(source,out,dest,True,owner);assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partial.append(role+'_'+kind)
strict=[]
for b in [b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":"\\ud800"}',b'\xff']:
 try:io.decode(b)
 except(ValueError,UnicodeError):strict.append(True)
 else:raise AssertionError('strict JSON')
try:pack([('x',1),('x',2)])
except ValueError:duplicate=True
else:raise AssertionError('duplicate final')
t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E975_worker.py','producer',root+'/full_positive/source.json',root+'/standalone.json'],root+'/standalone',20);io.write(root+'/standalone_terminal.json',t);assert t['returncode']==0 and t['child_ended']and io.read(root+'/standalone.json')['projection']['prediction_pass']is True
io.write(io.BASE+'/qualification.json',dict(status='PASS',cases=cases,fresh_full_outer_flows=full,real_both_position_partial_controls=partial,strict_JSON_refusals=strict,duplicate_final_refused=duplicate,standalone_success=True,owned_only=True,new_source_or_pixel_requests=0,actual_frozen_evaluation_not_run=True,all_owned_children_ended=True));print('E975 owned constructive-count/schema/fullfinal/process qualification PASS; no native/source data.')
