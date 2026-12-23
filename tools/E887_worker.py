from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
destination=(R/out).resolve();qualification=destination.is_relative_to(R/'results/E887/v1/qualification');prefix=destination.parent/(mode+'_source_cache') if qualification else R/'cache/E887'/(mode+'_source_cache');assert prefix.is_relative_to(R) and not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools import E887_io as io
from tools.E877_policy import redirect
environment=redirect(prefix.parent/(mode+'_environment'))
if qualification:assert io.synthetic(source);inputs=io.read(source);reg=inputs['reg'];raw=inputs['raw']
else:assert source==io.REG and out==io.BASE+'/run/'+mode+'.json';io.verify();io.assert_permit();reg=io.read(io.REG);raw=io.RAW
start=io.now()
if mode=='producer':
 from tools.E887_acquire import execute
 if qualification:
  from tools.E887_fixtures import opener
  value=execute(reg,str(destination.parent.relative_to(R)).replace('\\','/'),raw,opener(inputs))
 else:value=execute(reg,io.BASE+'/run',raw)
else:
 from tools.E887_reference import check
 folder=destination.parent.relative_to(R).as_posix();producer=io.read(folder+'/producer.json');value=check(producer['value'],reg,raw)
assert not any(n in sys.modules for n in ['torch','open_clip','numpy','PIL','safetensors'])
io.write(out,dict(utc=io.now(),execution_start_utc=start,pid=os.getpid(),parent_pid=os.getppid(),mode=mode,source_SHA256=io.sha(source),value=value,SYNTHETIC_SOURCE_FREE_STAGE=qualification,source_cache_prefix=str(prefix),fresh_prefix_before_research_imports=True,isolated_no_site_no_bytecode=True,cache_environment=environment));print('E887 '+mode+' receipt complete')
