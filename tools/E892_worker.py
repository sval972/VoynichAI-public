from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
destination=(R/out).resolve();qualification=destination.is_relative_to(R/'results/E892/v1/qualification');prefix=destination.parent/(mode+'_source_cache') if qualification else R/'cache/E892'/(mode+'_source_cache');assert prefix.is_relative_to(R) and not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools import E892_io as io
if qualification:assert io.synthetic(source);inputs=io.read(source);assert inputs['SYNTHETIC_NO_FONT_OR_TARGET_IMPORTS']
else:assert source==io.REG and out==io.BASE+'/run/'+mode+'.json';io.verify();io.assert_permit()
source_SHA256=io.sha(source)
if qualification:
 from tools.E892_fixtures import value as runtime_value
 value=runtime_value(inputs,mode,str(prefix),destination.parent.relative_to(R).as_posix())
else:
 from tools.E892_runtime import execute
 value=execute(mode,io.read(io.REG),io.inventory(),str(prefix),io.BASE+'/run')
io.write(out,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,source_SHA256=source_SHA256,value=value,SYNTHETIC_SOURCE_FREE_STAGE=qualification,source_cache_prefix=str(prefix),fresh_prefix_before_research_imports=True,isolated_no_site_no_bytecode=True));print('E892 '+mode+' bounded model-state receipt complete')
