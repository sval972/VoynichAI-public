from pathlib import Path
import sys,copy,json,math,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E861_io as io
from tools.E861_reference import calculations,compare,f32
from tools.E861_fixtures import receipt,origins
from tools.run_E861 import pipeline
from tools.E861_verify import check
from tools.E861_reader import text
TARGETS=['torch','torchvision','numpy','PIL','open_clip','timm','ftfy','huggingface_hub','transformers'];assert not any(k in sys.modules for k in TARGETS)
def forbid(event,args):
 if event=='import' and args[0].split('.')[0]in TARGETS:raise RuntimeError('source-free qualification target import forbidden')
sys.addaudithook(forbid)
OUT=io.BASE+'/qualification';io.local(OUT).mkdir();inputs=io.read('data/metadata/E861_synthetic_inputs.json');reg=io.read(io.REG);ref=calculations(inputs);cases=[]
assert ref['operations']['matmul']==[[-2.125,.25,3.75],[5.625,-2.375,.875],[-4.34375,-2.5625,3.4375]];cases.append('hand_calculated_matrix')
v=copy.deepcopy(inputs);v['x']=[[0.,0.]];v['cosine_a']=[1.,0.];v['cosine_b']=[1.,0.];gold=calculations(v);assert gold['operations']['softmax']==[[.5,.5]] and gold['operations']['layer_norm']==[[0.,0.]] and gold['operations']['gelu']==[[0.,0.]] and gold['operations']['cosine']==1.;cases.append('analytic_zero_row_identical_cosine')
v['cosine_b']=[-1.,0.];assert calculations(v)['operations']['cosine']==-1.;v['cosine_b']=[0.,1.];assert calculations(v)['operations']['cosine']==0.;cases.append('opposite_orthogonal_cosine')
assert f32(1+2**-24)==1 and f32(1+3*2**-24)==1+2**-22;cases.append('IEEE_float32_round_even')
base=receipt(inputs,reg,R);assert compare(base,ref,inputs,reg['expected_versions'],origins(reg,R))['passed'];cases.append('synthetic_receipt_all_pass')
def bad(label,change):
 v=copy.deepcopy(base);change(v)
 try:passed=compare(v,ref,inputs,reg['expected_versions'],origins(reg,R))['passed']
 except ValueError:passed=False
 assert not passed,label;cases.append(label)
bad('wrong_value',lambda v:v['operations']['float64']['matmul']['values'][0].__setitem__(0,100.))
bad('wrong_shape',lambda v:v['operations']['float64']['matmul'].__setitem__('shape',[1,9]))
bad('wrong_device',lambda v:v['operations']['float64']['matmul'].__setitem__('device','cuda:0'))
bad('wrong_dtype',lambda v:v['operations']['float64']['matmul'].__setitem__('dtype','float32'))
bad('nonfinite',lambda v:v['operations']['float64']['matmul']['values'][0].__setitem__(0,float('nan')))
bad('wrong_version',lambda v:v['versions'].__setitem__('torch','SYNTHETIC_WRONG'))
bad('wrong_origin',lambda v:v['origins'].__setitem__('torch',str(R/'tmp/OUTSIDE_FIXED_SITE.py')))
bad('repeat_failed',lambda v:v['operations']['float64']['matmul'].__setitem__('repeat_equal',False))
bad('network_attempt',lambda v:v.__setitem__('network_attempts',['SYNTHETIC_DENIED']))
bad('RGB_exact_wrong',lambda v:v['RGB']['values'][0][0].__setitem__(0,.001))
bad('RGB_noncontiguous',lambda v:v['RGB'].__setitem__('contiguous',False))
bad('RGB_normalization_wrong',lambda v:v['RGB']['normalized_values'][0][0].__setitem__(0,100.))
bad('operation_missing',lambda v:v['operations']['float32'].pop('gelu'))
bad('ragged_values',lambda v:v['operations']['float64']['matmul']['values'][0].pop())
source=OUT+'/fixture_inputs.json';io.write(source,inputs);stages=[]
for label in ['good','failed_worker','missing_result','timeout','deadline','corrupt_result','import_refusal','network_receipt']:
 out=OUT+'/stage_'+label
 def owner(cmd,stem,timeout):
  if label=='failed_worker':io.write(cmd[-1],dict(SYNTHETIC_exclusive_collision=True))
  s=io.owned(cmd,stem,.000001 if label=='timeout' else timeout)
  if label=='missing_result' and s['returncode']==0:io.local(cmd[-1]).rename(io.local(cmd[-1]+'.preserved'))
  if label in ['import_refusal','network_receipt'] and s['returncode']==0 and cmd[-3]=='producer':
   path=cmd[-1];v=io.read(path);io.local(path).rename(io.local(path+'.original_synthetic'))
   if label=='import_refusal':v.update(ready=False,value=None,diagnostic=dict(type='SYNTHETIC_ImportError',message='source-free injected refusal, no package import'))
   else:v['value']['network_attempts']=['SYNTHETIC_DENIED_NOT_REAL_SOCKET']
   v['SYNTHETIC_injected_contract_receipt_not_actual_observation']=True;io.write(path,v)
  return s
 ticks=iter([0,301,302]) if label=='deadline' else None;ready=pipeline(out,source,owner=owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if label=='corrupt_result':
  path=out+'/reference.json';v=io.read(path);io.local(path).rename(io.local(out+'/original_reference.json'));v['value']['operations']['cosine']+=1;io.write(path,v)
  try:check(out,source)
  except AssertionError:stages.append(dict(mode=label,corruption_rejected=True))
  else:raise AssertionError(label)
 else:
  a=check(out,source);assert (a['P0']=='PASS_SCOPED_PROVENANCE')==ready==(label in ['good','import_refusal','network_receipt']);assert (a['P1']=='SELECTED_CPU_NUMERICS_PASS')==(label=='good');stages.append(dict(mode=label,complete=ready,P1=a['P1']))
  if label=='good':assert text(a).isascii()
controls=[]
for label,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',.1)]:
 s=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','-c',code],OUT+'/process_'+label,timeout);io.write(OUT+'/process_'+label+'_terminal.json',s);assert s['child_ended'] and s['timeout']==(label=='timeout') and (s['returncode']==0)==(label=='success');controls.append(label)
readers=[]
for label in ['COMPLETE','PARTIAL','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 root=OUT+'/nested/reading_'+label;io.local(root).mkdir(parents=True);io.write(root+'/intent.json',dict(utc=io.now(),SYNTHETIC=True));path=root+'/input.json'
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"status":"COMPLETE","note":"\\ud800"}')
 else:io.local(path).write_bytes(json.dumps(dict(status=label,note='SYNTHETIC العربية 🙂 strictbytes.'),ensure_ascii=False).encode())
 s=io.owned([io.WORKER,'-X','utf8','tools/record_E861_reading.py',root,path],root+'/child',10);io.write(root+'/terminal.json',s);assert s['child_ended'] and (s['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR']);readers.append(label)
assert not any(k in sys.modules for k in TARGETS)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_staged_driver_cases=stages,real_owned_process_controls=controls,actual_reader_cases=readers,no_target_imports_or_numeric_runtime_observations=True,synthetic_receipts_not_Torch_results=True));print(json.dumps(dict(status='PASS',checks=len(cases),stages=len(stages))))
