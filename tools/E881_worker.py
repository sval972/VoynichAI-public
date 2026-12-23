from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
destination=(R/out).resolve();qualification=destination.is_relative_to(R/'results/E881/v1/qualification');prefix=destination.parent/(mode+'_source_cache') if qualification else R/'cache/E881'/(mode+'_source_cache');assert not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
import tokenize
from tools import E881_io as io
if qualification:assert io.synthetic(source);inputs=io.read(source);data=inputs['data']
else:assert source==io.REG and out==io.BASE+'/run/'+mode+'.json';io.verify();io.assert_permit();data=io.read(io.REG)
assert io.local(data['source']).stat().st_size<=data['source_cap'];raw=io.local(data['source']).read_bytes();assert io.sha(data['source'])==data['source_SHA256']
if mode=='producer':from tools.E881_producer import analyze
else:from tools.E881_reference import analyze
try:value=analyze(raw,data)
except (ValueError,SyntaxError,UnicodeError,tokenize.TokenError,AssertionError) as e:value=dict(ready=False,diagnostic=dict(type=type(e).__name__,message=e.args[0] if e.args and type(e.args[0])is str and len(e.args[0])<=256 and '\n'not in e.args[0] else 'BOUNDED_SOURCE_PARSE_REFUSAL'))
if qualification and inputs.get('wrong_producer') and mode=='producer' and value['ready']:value['units'][0]['excerpt_SHA256']='0'*64
assert not any(m in sys.modules for m in ['torch','torchvision','open_clip','timm','numpy','PIL','ftfy','safetensors','pydantic','pydantic_core'])
io.write(out,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,source_SHA256=io.sha(source),value=value,SYNTHETIC_SOURCE_FREE_STAGE=qualification,source_cache_prefix=str(prefix),fresh_prefix_before_research_imports=True,isolated_no_site_no_bytecode=True,no_target_imports_or_source_execution=True));print('E881 '+mode+' complete')
