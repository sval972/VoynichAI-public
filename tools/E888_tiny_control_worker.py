from pathlib import Path
import sys,os,json,copy,hashlib,struct,pickle
R=Path(__file__).resolve().parents[1];out=sys.argv[1];destination=(R/out).resolve();assert destination.is_relative_to(R/'results/E888/v1/qualification') and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
prefix=destination.parent/'tiny_source_cache';assert not prefix.exists();prefix.mkdir();sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools import E888_io as io
from tools.E888_session import begin,imports,stage,finish
from tools.E888_producer import evaluate as producer,scan
from tools.E888_reference import evaluate as reference,inspect
from tools.E888_tiny_fixtures import UnsafeGlobal
reg=io.read(io.REG);inventory=io.inventory();root=destination.parent;folder=root.relative_to(R).as_posix();ctx=begin(reg,inventory,prefix,folder,[]);cases=[];diagnostic=None
try:
 with ctx['adapter']:
  modules=imports(ctx);torch=modules['torch'];np=modules['numpy'];torch.manual_seed(7);stage(ctx,'TINY_SYNTHETIC_ONLY')
  tiny=copy.deepcopy(reg);tiny.update(expected_state_keys=2,expected_total_numel=8,expected_tensor_payload_bytes=32);shapes={'weight':[2,3],'bias':[2]}
  def model():
   value=torch.nn.Linear(3,2,device='cpu',dtype=torch.float32);value.eval();return value
  values=dict(weight=torch.tensor([[.25,-.5,1.5],[2.,0.,-3.5]],dtype=torch.float32),bias=torch.tensor([1.,-1.],dtype=torch.float32));good=root/'good.pt';torch.save(values,good)
  for name,fn in [('producer',producer),('reference',reference)]:
   loaded=torch.load(good,weights_only=True,map_location='cpu',mmap=False);result=fn(loaded,model(),tiny,torch,np,expected=shapes) if name=='reference' else fn(loaded,model(),tiny,torch,np);assert result['positive'] and result['key_count']==2
   expected={'bias':hashlib.sha256(struct.pack('<2f',1.,-1.)).hexdigest(),'weight':hashlib.sha256(struct.pack('<6f',.25,-.5,1.5,2.,0.,-3.5)).hexdigest()};assert {r['key']:r['payload_SHA256'] for r in result['records']}==expected;cases.append(name+'_tiny_restricted_load_strict_exact_hand_bytes')
  mutations=[('nested',lambda x:{'state_dict':x}),('non_tensor',lambda x:{**x,'bias':'SYNTHETIC'}),('missing',lambda x:{'weight':x['weight']}),('wrongshape',lambda x:{**x,'weight':x['weight'].reshape(3,2)}),('F16',lambda x:{k:v.half() for k,v in x.items()}),('nonfinite',lambda x:{**x,'bias':torch.tensor([float('nan'),-1.])}),('noncontiguous',lambda x:{**x,'weight':torch.arange(12,dtype=torch.float32).reshape(2,6)[:,::2]})]
  for label,mutate in mutations:
   path=root/(label+'.pt');torch.save(mutate(values),path)
   for name,fn in [('producer',producer),('reference',reference)]:
    source=torch.load(path,weights_only=True,map_location='cpu',mmap=False)
    try:fn(source,model(),tiny,torch,np,expected=shapes) if name=='reference' else fn(source,model(),tiny,torch,np)
    except (ValueError,RuntimeError,TypeError):cases.append(name+'_'+label+'_refused')
    else:raise AssertionError(name+label)
  for label,value,shape in [('scalar',torch.tensor(.25,dtype=torch.float32),[]),('empty',torch.empty(0,dtype=torch.float32),[0])]:
   spec={**tiny,'expected_state_keys':1,'expected_total_numel':value.numel(),'expected_tensor_payload_bytes':4*value.numel()};data={'probe':value};a=scan(data,{'probe':shape},spec,torch,np);b=inspect(data,{'probe':shape},spec,torch);assert a==b;cases.append(label+'_independent_view_hash_agreement')
  marker=root/'MUST_NOT_CREATE';unsafe=root/'unsafe_global.pt';torch.save(UnsafeGlobal(marker),unsafe)
  try:torch.load(unsafe,weights_only=True,map_location='cpu',mmap=False)
  except pickle.UnpicklingError:cases.append('restricted_global_refused_without_execution')
  else:raise AssertionError('UNSAFE_GLOBAL_NOT_REFUSED')
  assert not marker.exists() and not ctx['policy'].denied
except (ImportError,OSError,RuntimeError,ValueError,AssertionError,TypeError,AttributeError,pickle.UnpicklingError) as error:diagnostic=dict(type=type(error).__name__,message_omitted=True)
value=finish(ctx);value.update(cases=cases,case_count=len(cases),diagnostic=diagnostic,actual_weightloads_or_ViTconstruction=0,owned_tiny_Torch_runtime_imports=True,unsafe_marker_absent=not(root/'MUST_NOT_CREATE').exists());io.write(out,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),value=value));assert diagnostic is None;print(json.dumps(dict(status='PASS',cases=len(cases),real_API_queries=len(value['adapter']['events']),real_platform_slot_restored=value['adapter']['restored_is_original'])))
