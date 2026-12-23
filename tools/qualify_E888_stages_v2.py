from pathlib import Path
import sys,json,time,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E888_io as io
from tools.E888_fixtures import make
from tools.run_E888 import pipeline
from tools.E888_verify import check,evaluate
from tools.E888_state_reference import verify as state_verify
from tools.E888_reader import text
OUT=io.BASE+'/qualification/stages_v2';io.local(OUT).mkdir(parents=True);cases=[];stages=[]
for variant in ['good','caught_load_failure','wrong_shape','wrong_payload','wrong_counts','wrong_source_identity','software_unknown','audit_denied','adapter_not_restored']:
 folder=OUT+'/'+variant;inputs=make(folder,variant);source=folder+'/inputs.json';io.write(source,inputs);assert pipeline(folder+'/run',source);a=check(folder+'/run',source);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_restricted_load_and_strict_state_agree']==(variant=='good'),(variant,a['evaluation']);cases.append('staged_'+variant)
 if variant=='good':good=a;good_inputs=inputs
s=text(good);assert s.isascii() and len(s)<=12000 and 'SYNTHETIC_FRESH_PREFIX'not in s and '/qualification/'not in s and 'SYNTHETIC_OPAQUE_WEIGHTS'not in s and 'SYNTHETIC_SIGNED_KEY'not in s;cases.append('summary_no_software_weight_paths_or_signed_queries')
bad=copy.deepcopy(good);bad['producer_record']['value']['diagnostic']={'code':'X'*12001}
try:text(bad)
except ValueError:cases.append('summary_cap_refused')
else:raise AssertionError('cap')
p=good['producer_record']['value']
for label,change in [('positive',lambda x:x['state'].__setitem__('positive',False)),('counts',lambda x:x['state'].__setitem__('key_count',3)),('schema_SHA',lambda x:x['state'].__setitem__('schema_SHA256','0'*64)),('payload_SHA',lambda x:x['state']['records'][0].__setitem__('payload_SHA256','0'*64)),('payload_finite',lambda x:x['state']['records'][0].__setitem__('finite',False)),('dtype',lambda x:x['state']['records'][0].__setitem__('dtype','torch.float16')),('strict_missing',lambda x:x['state'].__setitem__('missing_keys',['SYNTHETIC'])),('model_eval',lambda x:x.__setitem__('model_eval',False)),('file_after',lambda x:x['weight_after'].__setitem__('SHA256','0'*64)),('allowlist',lambda x:x.__setitem__('unsafe_allowlist_or_parameter_adaptation',True)),('forward',lambda x:x.__setitem__('no_forward',False))]:
 v=copy.deepcopy(p);change(v);assert not state_verify(v,good_inputs['reg'],True)['valid'],label;cases.append('independent_state_receipt_refusal_'+label)
for mode in ['failed_worker','missing_result','timeout','deadline','corrupt_receipt']:
 folder=OUT+'/stage_'+mode;inputs=make(folder);source=folder+'/inputs.json';io.write(source,inputs)
 def owner(cmd,stem,timeout):
  producer='producer'in cmd
  if producer and mode=='failed_worker':io.write(stem+'.json',dict(SYNTHETIC_COLLISION=True))
  s=io.owned(cmd,stem,.000001 if producer and mode=='timeout' else timeout)
  if producer and mode=='missing_result' and s['returncode']==0:io.local(stem+'.json').rename(io.local(folder+'/preserved_producer.json'))
  return s
 ticks=iter([0,901,902]) if mode=='deadline' else None;complete=pipeline(folder+'/run',source,owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if mode=='corrupt_receipt':
  path=folder+'/run/reference.json';v=io.read(path);io.local(path).rename(io.local(folder+'/preserved_reference.json'));v['source_SHA256']='0'*64;io.write(path,v)
  try:check(folder+'/run',source)
  except AssertionError:stages.append(dict(mode=mode,corrupt_receipt_refused=True))
  else:raise AssertionError(mode)
 else:a=check(folder+'/run',source);assert not complete and a['P0']=='PARTIAL_REQUIRED_STAGE_OR_DEADLINE';stages.append(dict(mode=mode,P0=a['P0']))
assert not io.local(io.BASE+'/run').exists() and not (R/'cache/E888').exists() and not any(n in sys.modules for n in ['torch','open_clip','numpy','PIL','safetensors']);reused=['results/E883/v1/qualification_adapter_v3.json','results/E883/v1/qualification_stages_v2.json','results/E865/v1/qualification.json','results/E865/v1/qualification_batch.json'];assert all(io.read(p)['status']=='PASS' for p in reused)
io.write(io.BASE+'/qualification_stages_v2.json',dict(utc=io.now(),status='PASS',source_free_simulation=True,case_count=len(cases),cases=cases,staged_failures=stages,actual_weightloads_ViT_or_target_imports=0,all_owned_children_ended=True,reused_E883_adapter_CPU_E865_reader_process_gate_NOTfresh=True,reused_bindings={p:io.sha(p) for p in reused}));print(json.dumps(dict(status='PASS',cases=len(cases),staged_failures=len(stages))))
