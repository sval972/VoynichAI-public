from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
destination=(R/out).resolve();qualification=destination.is_relative_to(R/'results/E889/v1/qualification');prefix=destination.parent/(mode+'_source_cache') if qualification else R/'cache/E889'/(mode+'_source_cache');assert prefix.is_relative_to(R) and not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools import E889_io as io
from tools.E877_policy import Policy,redirect
environment=redirect(prefix.parent/(mode+'_environment'))
if qualification:assert io.synthetic(source);reg=io.read(source)['reg'];assert io.synthetic(reg['font_source']['path']) and io.synthetic(reg['raw_copy'])
else:assert source==io.REG and out==io.BASE+'/run/'+mode+'.json';io.verify();io.assert_permit();reg=io.read(io.REG)
if mode=='producer':from tools.E889_producer import execute
else:from tools.E889_reference import execute
input_SHA=io.sha(source);start=io.now();write_roots=[destination.parent,prefix,prefix.parent/(mode+'_environment')]+([io.local(reg['raw_copy']).parent] if mode=='producer' else []);policy=Policy(R,write_roots,read_roots=[R/'tools',*write_roots],read_files=[Path(reg['font_source']['path']),io.local(reg['raw_copy'])]);policy.install();value=execute(reg) if mode=='producer' else execute(reg,R);value.update(denied_audit_attempts=policy.denied,source_cache_pyc_count=len(list(prefix.rglob('*.pyc'))),cache_environment=environment,no_network_model_font_parser_or_glyphs=True)
assert not any(n in sys.modules for n in ['torch','open_clip','numpy','PIL','fontTools']);io.write(out,dict(utc=io.now(),execution_start_utc=start,pid=os.getpid(),parent_pid=os.getppid(),mode=mode,source_SHA256=input_SHA,value=value,SYNTHETIC_SOURCE_FREE_STAGE=qualification,source_cache_prefix=str(prefix),fresh_prefix_before_research_imports=True,isolated_no_site_no_bytecode=True));print('E889 '+mode+' byte-identity receipt complete')
