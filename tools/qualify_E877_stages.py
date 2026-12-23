from pathlib import Path
import sys,json,time,copy,types,hashlib
from importlib.machinery import ModuleSpec
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E877_io as io
from tools.E877_fixtures import make
from tools.E877_runtime import primary,module_files
from tools.run_E877 import pipeline
from tools.E877_verify import check
OUT=io.BASE+'/qualification/stages';io.local(OUT).mkdir(parents=True);stages=[];cases=[]
for variant in ['good','caught_runtime_failure','wrong_tokens','version_mismatch','wrong_origin','audit_denied','site_reordered','unknown_module','changed_loaded_identity','wrong_payload']:
 folder=OUT+'/'+variant;inputs=make(folder,variant);source=folder+'/inputs.json';io.write(source,dict(inputs=inputs));assert pipeline(folder+'/run',source);a=check(folder+'/run',source);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_all_gates_pass']==(variant=='good'),(variant,a['evaluation']);cases.append(dict(variant=variant,P0=a['P0'],P1=a['P1']))
 if variant=='good':good_inputs=inputs;good_audit=a
for mode in ['failed_worker','missing_result','timeout','deadline','corrupt_receipt']:
 folder=OUT+'/stage_'+mode;inputs=make(folder);source=folder+'/inputs.json';io.write(source,dict(inputs=inputs))
 def owner(cmd,stem,timeout):
  producer='producer'in cmd
  if producer and mode=='failed_worker':io.write(stem+'.json',dict(SYNTHETIC_COLLISION=True))
  s=io.owned(cmd,stem,.000001 if producer and mode=='timeout' else timeout)
  if producer and mode=='missing_result' and s['returncode']==0:io.local(stem+'.json').rename(io.local(folder+'/preserved_producer.json'))
  return s
 ticks=iter([0,421,422]) if mode=='deadline' else None;complete=pipeline(folder+'/run',source,owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if mode=='corrupt_receipt':
  path=folder+'/run/reference.json';r=io.read(path);io.local(path).rename(io.local(folder+'/original_reference.json'));r['source_SHA256']='0'*64;io.write(path,r)
  try:check(folder+'/run',source)
  except AssertionError:stages.append(dict(mode=mode,corruption_rejected=True))
  else:raise AssertionError(mode)
 else:
  a=check(folder+'/run',source);assert not complete and a['P0']=='PARTIAL_REQUIRED_STAGE_OR_DEADLINE';stages.append(dict(mode=mode,P0=a['P0']))
# Independent of fake process receipts, exercise the real introspection helper.
index={r['path'].casefold():r for r in good_inputs['inventory']['unique_files']};target=good_inputs['reg']['primary_imports'][0];module=types.ModuleType('SYNTHETIC_PRIMARY');module.__file__=target['expected_path'];module.__version__='1.0';assert primary(module,target,index)['version_attribute_status']=='MATCH';cases.append('primary_current_origin_version_SHA')
del module.__version__;assert primary(module,target,index)['version_attribute_status']=='UNKNOWN_ABSENT';cases.append('absent_version_remains_UNKNOWN')
module.__version__='WRONG'
row=primary(module,target,index);assert row['version_attribute_status']=='MISMATCH_OR_UNSUPPORTED_TYPE' and row['version_attribute']=='WRONG' and row['version_attribute_type']=='builtins.str';cases.append('present_mismatch_value_type_retained_before_controller_refusal')
builtin=types.ModuleType('SYNTHETIC_BUILTIN');builtin.__spec__=ModuleSpec(builtin.__name__,loader=None,origin='built-in');frozen=types.ModuleType('SYNTHETIC_FROZEN');frozen.__spec__=ModuleSpec(frozen.__name__,loader=None,origin='frozen')
class Lazy(types.ModuleType):
 def __getattr__(self,key):raise AssertionError('lazy attribute introspection:'+key)
lazy=Lazy('SYNTHETIC_LAZY');rows=module_files(index,good_inputs['reg']['ordered_canonical_sites'],[(m.__name__,m) for m in [builtin,frozen,lazy]]);assert {r['kind'] for r in rows}=={'built-in','frozen','NONFILE'};cases.append('builtin_frozen_lazy_no_file_assumption_or_getattr')
old=io.read('results/E865/v1/qualification.json');batch=io.read('results/E865/v1/qualification_batch.json');assert old['status']==batch['status']=='PASS' and len(old['actual_reader_cases'])==5 and len(old['real_owned_process_controls'])==3 and len(batch['release_gate_cases'])==10
assert not io.local(io.BASE+'/run').exists() and not (io.R/'cache/E877').exists() and not any(n in sys.modules for n in ['torch','torchvision','open_clip','timm','numpy','PIL','safetensors','sentencepiece'])
io.write(io.BASE+'/qualification_stages.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),logical_and_introspection_cases=cases,real_staged_driver_cases=stages,reused_E865_reader5_process3_gate10_not_fresh=True,reused_bindings={p:io.sha(p) for p in ['results/E865/v1/qualification.json','results/E865/v1/qualification_batch.json']},fake_receipts_for_orchestration_not_target_API_or_real_tokenizer_evidence=True,no_actual_target_imports_BPE_asset_weights_model_images_native=True,all_owned_children_ended=True));print(json.dumps(dict(status='PASS',logical_introspection_cases=len(cases),staged_failures=len(stages))))
