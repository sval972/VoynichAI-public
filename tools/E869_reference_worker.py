from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E869_io as io,E869_reference as q
from tools.E869_inputs import inputs,confined
source,writer,out=sys.argv[1:];assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.version_info[:2]==(3,12);synthetic=io.synthetic(out)
if not synthetic:io.verify();io.assert_launch_permit();assert source==io.REG and writer==io.BASE+'/run/writer.json' and out==io.BASE+'/run/reference.json'
else:assert io.synthetic(source) and io.synthetic(writer)
data=inputs(source,io.BASE,io.REG);root,site=confined(data,io.BASE,synthetic);w=io.read(writer);value=None;reason=None;verified=None
try:value=q.plan(data);ready=True
except (ValueError,UnicodeError) as e:ready=False;reason=dict(type=type(e).__name__,message=str(e))
assert w['source_SHA256']==io.sha(source) and w['ready']==ready
if ready:assert value==w['plan'] and w['written_files']==value['files'];verified=q.verify_filesystem(data,value)
else:assert not root.exists() and w['written_files']==[]
assert not any(n in sys.modules for n in ['open_clip','timm','ftfy','huggingface_hub','sentencepiece','safetensors','wcwidth','torch','torchvision','numpy','PIL'])
io.write(out,dict(utc=io.now(),source_SHA256=io.sha(source),writer_SHA256=io.sha(writer),ready=ready,reason=reason,plan=value,verified_filesystem=verified,source_refusal_reproduced=not ready,no_target_execution_or_requests=True));print(json.dumps(dict(ready=ready,file_count=0 if verified is None else verified['file_count'])))
