from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
destination=(R/out).resolve();qualification=destination.is_relative_to(R/'results/E882/v1/qualification');prefix=destination.parent/(mode+'_source_cache') if qualification else R/'cache/E882'/(mode+'_source_cache');assert not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools import E882_io as io
if qualification:assert io.synthetic(source);inputs=io.read(source);spec=inputs['spec']
else:assert source==io.REG and out==io.BASE+'/run/'+mode+'.json';io.verify();io.assert_permit();spec=io.read(io.REG)
from tools.E877_policy import Policy,redirect
envroot=destination.parent/(mode+'_environment') if qualification else R/'cache/E882'/(mode+'_environment');environment=redirect(envroot);read_files=[io.local(source)]
if not qualification:read_files+=[io.local(p) for p in set(io.read(io.REG)['bindings'])|set(io.read('data/metadata/E882_code_freeze.json')['bindings'])|{'data/metadata/E882_code_freeze.json',io.BASE+'/launch_permit.json'}]
policy=Policy(R,[destination.parent,envroot,prefix],read_roots=[R/'tools'],read_files=read_files);policy.install()
if qualification:
 from tools.E882_fixtures import fake_provider
 query=fake_provider(inputs['fake'])
else:query=getattr(sys,'getwindowsversion',None)
if mode=='producer':from tools.E882_producer import capture
else:from tools.E882_reference import capture
value=capture(query,spec)
if qualification and inputs.get('wrong_producer') and mode=='producer' and value['ready']:value['observation']['named']['major']['value']+=1
assert not any(m in sys.modules for m in ['torch','torchvision','open_clip','timm','numpy','PIL','ftfy','safetensors','pydantic','pydantic_core'])
io.write(out,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,source_SHA256=io.sha(source),value=value,SYNTHETIC_SOURCE_FREE_STAGE=qualification,source_cache_prefix=str(prefix),fresh_prefix_before_research_imports=True,isolated_no_site_no_bytecode=True,source_cache_pyc_count=len(list(prefix.rglob('*.pyc'))),denied_audit_attempts=policy.denied,cache_environment=environment,no_target_packages_model_images_manuscript=True,query_API='sys.getwindowsversion' if not qualification else 'SYNTHETIC_FAKE_API'));print('E882 '+mode+' complete')
