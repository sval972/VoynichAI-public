from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
destination=(R/out).resolve();qualification=destination.is_relative_to(R/'results/E879/v1/qualification');prefix=destination.parent/(mode+'_source_cache') if qualification else R/'cache/E879'/(mode+'_source_cache');assert not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools import E879_io as io
if qualification:assert io.synthetic(source);inputs=io.read(source);data=inputs['data']
else:assert source==io.REG and out==io.BASE+'/run/'+mode+'.json';io.verify();io.assert_permit();data=io.data(io.read(source))
if mode=='producer':from tools.E879_producer import snapshot as analyze
else:from tools.E879_reference import snapshot as analyze
value=analyze(data,io.R)
if qualification and inputs.get('wrong_producer') and mode=='producer':value['rows'][0]['bytes']+=1
assert not any(m in sys.modules for m in ['torch','torchvision','open_clip','timm','numpy','PIL','ftfy','safetensors'])
io.write(out,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,source_SHA256=io.sha(source),value=value,SYNTHETIC_SOURCE_FREE_STAGE=qualification,source_cache_prefix=str(prefix),fresh_prefix_before_research_imports=True,isolated_no_site_no_bytecode=True,no_target_imports_model_images_native=True));print('E879 '+mode+' complete')
