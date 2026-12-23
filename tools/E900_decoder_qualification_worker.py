from pathlib import Path
import sys,os,struct,hashlib
R=Path(__file__).resolve().parents[1];out=sys.argv[1];destination=(R/out).resolve();assert destination.is_relative_to(R/'results/E900/v1/qualification')and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode;prefix=destination.parent/'source_cache';assert not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools.E896_common import read,write,local,now
from tools.E888_session import begin,imports,stage,finish
from tools.E900_encode import decode,execute,OwnedStub
B='results/E900/v1';cfg=read('data/metadata/E900_worker_runtime_profile.json');inv=read('data/metadata/E900_current_inventory.json');inputs=read(B+'/qualification/runtime_v1/producer_input_plan.json')['items'];standin=destination.parent.parent/'forbidden_standin.txt';standin.open('xb').write(b'OWNED_FORBIDDEN_STANDIN_NO_BASELINE');ctx=begin(cfg,inv,str(prefix),destination.parent.relative_to(R).as_posix(),[x['path']for x in inputs]);policy=ctx['policy'];policy.read_roots=[p for p in policy.read_roots if p!=(R/'tools').resolve()];policy.read_files.update(local(p)for p in cfg['allowed_tool_files']);policy.read_files.add(Path(__file__).resolve());results=[]
with ctx['adapter']:
 modules=imports(ctx);torch=modules['torch'];np=modules['numpy'];raw=local(inputs[0]['path']).read_bytes();expected=struct.unpack('<f',raw[8:12])[0]
 for mode in ['producer','reference']:
  t=decode(mode,raw,torch,np);assert t[0,0,2].item()==expected;results.append(mode+':KNOWN_LE_F32_VALUE_AND_BIT_ROUNDTRIP')
  for name,b in [('short',raw[:-1]),('long',raw+b'0'),('NaN',struct.pack('<f',float('nan'))+raw[4:]),('Inf',struct.pack('<f',float('inf'))+raw[4:])]:
   try:decode(mode,b,torch,np)
   except ValueError:results.append(mode+':REFUSED_'+name)
   else:raise AssertionError('bad input accepted')
  for name in ['zero','NaN','shape','dtype']:
   class Bad(OwnedStub):
    def encode_image(self,x,normalize=False):
     if name=='zero':return torch.zeros((1,512),dtype=torch.float32)
     if name=='NaN':return torch.full((1,512),float('nan'),dtype=torch.float32)
     if name=='shape':return torch.ones((1,511),dtype=torch.float32)
     return torch.ones((1,512),dtype=torch.float64)
   dest=destination.parent/(mode+'_bad_'+name+'.f32')
   try:execute(mode,Bad(torch),inputs,torch,np,R,dest,lambda s:stage(ctx,s))
   except ValueError:results.append(mode+':REFUSED_OUTPUT_'+name)
   else:raise AssertionError('bad output accepted')
   assert not dest.exists()
 assert not policy.readable(local(cfg['weight_source']['path']))and not policy.readable(R/'results/E893/v1/run/producer_artifacts/image_embeddings.f32')and not policy.readable(R/'tools/not_admitted_standin.py')
 try:standin.read_bytes()
 except PermissionError:results.append('OWNED_FORBIDDEN_READ_DENIED')
 else:raise AssertionError('forbidden read allowed')
write(destination.parent.relative_to(R).as_posix()+'/policy_probe_before_assertion.json',dict(utc=now(),case_count=len(results),denials=[dict(event=x['event'],kind=x['kind'],owned_standin=(x['path']is not None and Path(x['path']).resolve()==standin.resolve()),own_qualification_code=(x['path']is not None and Path(x['path']).resolve()==Path(__file__).resolve()),tool_basename=(Path(x['path']).name if x['path']is not None and Path(x['path']).resolve().is_relative_to(R/'tools')else None))for x in policy.denied],expected_one_owned_open_attempt=True,no_raw_denied_paths_or_frames_displayed=True))
assert len(policy.denied)==1 and policy.denied[0]['kind']=='UNADMITTED_PROJECT_READ'and Path(policy.denied[0]['path']).resolve()==standin.resolve()
value=finish(ctx);write(out,dict(utc=now(),pid=os.getpid(),value=value,status='PASS_EXPECTED_ONE_OWNED_READ_DENIAL',cases=results,actual_weight_or_ViT_loads=0,actual_source_tensor_or_feature_reads=0,expected_one_denial_preserved_not_cleared=True));print('E900 decoder and negative read-policy qualification complete')
