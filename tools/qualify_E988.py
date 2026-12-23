from pathlib import Path
import sys,copy,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E988_io as io
from tools.E988_content_A import inspect_problem as A
from tools.E988_content_B import inspect_problem as B
from tools.E988_qualification_helpers import problem,inputs,fresh
from tools.E988_driver import run
from tools.E988_report import qualify as report
from tools.E988_runtime import qualify as runtime
from tools.E988_private import snapshot,coordinates_equal
from tools.E988_view import project
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False)
math=io.read('results/E988/v1/math_qualification.json');assert math['status']=='PASS'and math['exhaustive_binary_pairs']>=961
for p,h in math['algorithm_bindings'].items():assert io.sha(p)==h,p
cases=[]
def test(name,edit=None,kind='positive',bad=False,want=True):
 folder=root+'/case_'+str(len(cases)).zfill(3);spec=problem(folder,kind)
 if edit:edit(spec)
 values=[]
 for role,fn in [('A',A),('B',B)]:
  try:values.append(fn(copy.deepcopy(spec),folder+'/'+role+'_diagnostics.json'))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError):values.append(None)
 assert values[0]==values[1],name
 if bad:assert values[0]is None,name
 else:assert values[0]is not None and values[0]['prediction_pass']is want,name
 cases.append(dict(name=name,expected='REFUSED'if bad else want));return spec,values[0]
for kind,want in [('positive',True),('negative',False),('censored',None),('nonpass',None)]:test(kind,kind=kind,want=want)
test('bad source hash',kind='refusal',bad=True)
for name,edit in [('extra spec',lambda s:s.update(extra=1)),('wrong version',lambda s:s.update(version='wrong')),('bool D',lambda s:s.update(fixed_distance=True)),('negative D',lambda s:s.update(fixed_distance=-1)),('large D',lambda s:s.update(fixed_distance=4097)),('wrong D',lambda s:s.update(fixed_distance=2)),('wrong multiplicity',lambda s:s.update(prior_path_count_cap2=2)),('bool multiplicity',lambda s:s.update(prior_path_count_cap2=True)),('changed costs',lambda s:s['costs'].update(match=1)),('bool costs',lambda s:s['costs'].update(match=False)),('changed orientation',lambda s:s.update(orientation='reverse')),('changed cell cap',lambda s:s.update(DP_cell_cap=1)),('changed majority',lambda s:s.update(primary_fraction=[2,3])),('bool majority',lambda s:s.update(primary_fraction=[True,2])),('changed viewcap',lambda s:s.update(projection_scalar_cap=8192)),('display flag',lambda s:s.update(no_source_text_display_new_request_or_native_input=False)),('missing input',lambda s:s.update(inputs=s['inputs'][:1])),('extra input field',lambda s:s['inputs'][0].update(extra=1)),('wrong bytes',lambda s:s['inputs'][0].update(bytes=1)),('bool bytes',lambda s:s['inputs'][0].update(bytes=True)),('wrong Git ID',lambda s:s['inputs'][0].update(git_blob_sha1='0'*40)),('scalar pin',lambda s:s.update(expected_scalars=[4,3])),('bool scalar',lambda s:s.update(expected_scalars=[True,3])),('outside private namespace',lambda s:s.update(private_root='results/E988/private_unowned'))]:
 # A different D is a completed contract refusal status, not a parser exception.
 if name=='wrong D':test(name,edit,want=None)
 else:test(name,edit,bad=True)
def rewrite(s,raw):
 p=io.local(s['inputs'][0]['local_path']);p.write_bytes(raw);s['inputs'][0].update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
test('invalid UTF8 exact pinned bytes',lambda s:rewrite(s,b'\xff'),bad=True)
def unicode_pair(s):
 for k in range(2):
  raw='é e\u0301\0\r\n'.encode();p=io.local(s['inputs'][k]['local_path']);p.write_bytes(raw);s['inputs'][k].update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
 s.update(expected_scalars=[7,7],fixed_distance=0,prior_path_count_cap2=1)
spec,v=test('all Unicode NUL and original CRLF kept',unicode_pair);assert v['inputs'][0]['CRLF']==1 and v['certificate']['universal_match_count']==7
def preexisting(s):
 for role in ['producer','reference']:
  folder=io.local(s['private_root']+'/'+role);folder.mkdir();(folder/'original_marker.bin').open('xb').write(b'owned preserve')
spec,_=test('private outputs refuse overwrite',preexisting,bad=True)
for role in ['producer','reference']:assert io.local(spec['private_root']+'/'+role+'/original_marker.bin').read_bytes()==b'owned preserve'
flows=[]
for kind,want in [('positive',True),('negative',False),('refusal',None),('nonpass',None),('censored',None)]:
 folder=root+'/full_'+kind;c,src,out,dest=inputs(folder,kind);fresh(c,folder+'/entry');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];assert len(project(a))<=4096
 assert a['complete_coordinate_bytes_compared_identical']is(True if kind in ['positive','negative','nonpass']else None);assert snapshot(io.read(src))==a['local_numerical_bindings'];flows.append(kind)
partials=[]
for role in ['producer','reference']:
 for kind,code,limit in [('failure','raise SystemExit(7)',20),('missing','pass',20),('deadline','import time;time.sleep(10)',.1)]:
  folder=root+'/partial_'+role+'_'+kind;c,src,out,dest=inputs(folder)
  def owner(command,stem,timeout):return io.owned([io.WORKER,'-I','-S','-B','-c',code],stem,limit)if command[7]==role else io.owned(command,stem,timeout)
  a=run(src,out,dest,True,owner);assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partials.append(role+'_'+kind)
folder=root+'/disagreement';c,src,out,dest=inputs(folder)
def changed(command,stem,timeout):
 t=io.owned(command,stem,timeout)
 if command[7]=='producer':v=io.read(command[-1]);v['projection']['P1']='OWNED_DISAGREEMENT';io.local(command[-1]).write_text(json.dumps(v),encoding='utf8')
 return t
a=run(src,out,dest,True,changed);assert a['P0']=='NOT_READY_ACTOR_DISAGREEMENT'and a['prediction_pass']is None
# Complete-byte comparator refuses both a missing file and an equal-length mutation.
folder=root+'/comparator';spec=problem(folder);private=spec['private_root'];io.local(private+'/producer').mkdir();io.local(private+'/reference').mkdir();io.local(private+'/producer/universal_match_u32le.bin').write_bytes(b'12345678');assert not coordinates_equal(private);io.local(private+'/reference/universal_match_u32le.bin').write_bytes(b'12345679');assert not coordinates_equal(private)
strict=[]
for raw in [b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":"\\ud800"}',b'\xff']:
 try:io.decode(raw)
 except(ValueError,UnicodeError):strict.append(True)
 else:raise AssertionError('strict JSON')
from tools.E918_controller import pack
try:pack([('x',1),('x',2)])
except ValueError:duplicate=True
else:raise AssertionError('duplicate final')
io.write(io.BASE+'/qualification.json',dict(status='PASS',math_qualification_SHA256=io.sha('results/E988/v1/math_qualification.json'),cases=cases,source_and_private_frames_verified=True,fresh_full_outer_flows=flows,real_both_position_partial_controls=partials,real_actor_disagreement=True,complete_coordinate_byte_comparator_missing_and_mutation_controls=True,strict_JSON_refusals=strict,duplicate_final_refused=duplicate,report_qualification=report(),runtime_qualification=runtime(),all_owned_children_ended=True,no_actual_source_computation=True))
print('E988 source-frame/private-output/majority/censor/refusal/process/report correctness PASS; owned inputs only.')
