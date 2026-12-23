from pathlib import Path
import sys,os,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E869_io as io,E869_contract as p
from tools.E869_inputs import inputs,confined
source,out=sys.argv[1:];assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.version_info[:2]==(3,13)
synthetic=io.synthetic(out)
if not synthetic:io.verify();io.assert_launch_permit();assert source==io.REG and out==io.BASE+'/run/writer.json'
else:assert io.synthetic(source)
data=inputs(source,io.BASE,io.REG);root,site=confined(data,io.BASE,synthetic);assert not root.exists(),'exclusive new root required';assert not io.local(out).exists() and not io.local(str(Path(out).with_name('prewrite.json'))).exists();begin=io.now();value=None;reason=None
try:value,payload=p.plan(data);ready=True
except (ValueError,UnicodeError) as e:ready=False;reason=dict(type=type(e).__name__,message=str(e))
io.write(str(Path(out).with_name('prewrite.json')).replace('\\','/'),dict(utc=io.now(),writer_pid=os.getpid(),source_SHA256=io.sha(source),ready=ready,reason=reason,plan=value,root_absent_before_writes=not root.exists()))
written=[]
if ready:
 root.mkdir();site.mkdir(parents=True)
 for f in value['files']:
  dest=io.local(data['overlay_site']+'/'+f['path']);assert dest.is_relative_to(root);dest.parent.mkdir(parents=True,exist_ok=True);b=payload[f['path']]
  with dest.open('xb') as handle:assert handle.write(b)==len(b)
  actual=dest.read_bytes();assert len(actual)==f['bytes'] and hashlib.sha256(actual).hexdigest()==f['SHA256'];written.append(f)
assert not any(n in sys.modules for n in ['open_clip','timm','ftfy','huggingface_hub','sentencepiece','safetensors','wcwidth','torch','torchvision','numpy','PIL'])
io.write(out,dict(utc=io.now(),started_utc=begin,writer_pid=os.getpid(),source_SHA256=io.sha(source),ready=ready,reason=reason,plan=value,written_files=written,overlay_root=data['overlay_root'],overlay_site=data['overlay_site'],no_target_execution_request_resolver_or_existing_site_mutation=True));print(json.dumps(dict(ready=ready,written_files=len(written))))
