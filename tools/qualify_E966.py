from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E966_io as io
from tools.E966_labels_A import inspect_inventory as A
from tools.E966_labels_B import inspect_inventory as B
from tools.E966_qualification_helpers import inventory,inputs,fresh
from tools.E966_driver import run
from tools.E918_controller import pack
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def test(name,v,expected=None,bad=False):
 out=[]
 for f in [A,B]:
  try:out.append(f(copy.deepcopy(v)))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):out.append(None)
 assert out[0]==out[1],name
 if bad:assert out[0]is None,name
 else:assert out[0]is not None and out[0]['prediction_pass']is expected,name
 cases.append(dict(name=name,expected='REFUSED'if bad else expected));return out[0]
for label,pred in [('white.tif',True),('DARK.tif',True),('calib.tif',True),('CALIBRATION.tif',True),('reference.tif',True),('reflector.tif',True),('flatfield.tif',True),('flat-field.tif',True),('flat_field.tif',True),('flat field.tif',True),('flat___field.tif',True),('flat____field.tif',False),('flat\tfield.tif',False),('flat\nfield.tif',False),('flat\u00a0field.tif',False),('darkroom.tif',False),('whitening.tif',False),('xwhite.tif',False),('white4.tif',False),('4dark.tif',False),('éwhite.tif',True),('WHİTE.tif',False),('ordinary.tif',False),('image_reference_01.tif',True),('white-dark.tif',True)]:
 p=test(label,inventory([label]),pred)
 if pred:
  for m in p['rows'][0]['matches']:assert label[m['start']:m['end']]==m['literal']
v=inventory(['ordinary','dark','white']);p=test('source order',v,True);assert p['selected_record']['row_index']==1
v=inventory(['white','white']);v['groups'][0]['observed_rows'][1]['doc_id']='owned_0';v['groups'][0]['observed_rows'][1]['explicit_id_values']=['owned_0'];p=test('duplicate IDs retained',v,True);assert p['observed_row_count']==2 and p['matching_row_count']==2 and p['occurrence_count']==2
v=inventory(['white']);v['groups'].append(copy.deepcopy(v['groups'][0]));p=test('separate groups retained',v,True);assert p['group_count']==2 and p['matching_row_count']==2
test('empty rows',inventory([]),False);test('16 occurrences',inventory(['white '*16]),True);test('17 occurrences',inventory(['white '*17]),bad=True);test('64 rows',inventory(['normal']*64),False);test('65 rows',inventory(['normal']*65),bad=True);test('800 label',inventory(['x'*800]),False);test('801 label',inventory(['x'*801]),bad=True)
for name,edit in [('missing root',lambda v:v.pop('groups')),('extra root',lambda v:v.update(extra=True)),('groups type',lambda v:v.update(groups=False)),('zero groups',lambda v:v.update(groups=[])),('group status',lambda v:v['groups'][0].update(metadata_request_status='')),('row type',lambda v:v['groups'][0]['observed_rows'].__setitem__(0,False)),('row errors',lambda v:v['groups'][0]['observed_rows'][0].update(errors=['owned refusal'])),('candidate bool',lambda v:v['groups'][0]['observed_rows'][0].update(f1r_identity_candidate=1)),('ID mismatch',lambda v:v['groups'][0]['observed_rows'][0].update(explicit_id_values=['different'])),('ID empty',lambda v:v['groups'][0]['observed_rows'][0].update(explicit_id_values=[])),('ID invalid',lambda v:v['groups'][0]['observed_rows'][0].update(doc_id='wrong/ID')),('name type',lambda v:v['groups'][0]['observed_rows'][0].update(raw_name_text=False)),('empty name',lambda v:v['groups'][0]['observed_rows'][0].update(raw_name_text='')),('surrogate',lambda v:v['groups'][0]['observed_rows'][0].update(raw_name_text='\ud800')),('root bool',lambda v:v.update(P1=1))]:
 v=inventory();edit(v);test(name,v,bad=True)
full=[]
for kind,want in [('positive',True),('negative',False),('refusal',None),('empty',False)]:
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
t=io.owned([io.WORKER,'-I','-S','-B','-c','print(1)'],root+'/standalone',20);io.write(root+'/standalone_terminal.json',t);assert t['returncode']==0 and t['child_ended'];io.write(io.BASE+'/qualification.json',dict(status='PASS',cases=cases,fresh_full_outer_flows=full,real_both_position_partial_controls=partial,strict_JSON_refusals=strict,duplicate_final_refused=duplicate,standalone_success=True,owned_only=True,new_source_or_pixel_requests=0,actual_inventory_predicate_not_run=True,all_owned_children_ended=True));print('E966 label/schema/source-order/fullfinal/process qualification PASS; owned metadata only.')
