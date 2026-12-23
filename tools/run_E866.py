from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E866_io as io,E866_contract as p

def pipeline(out,source,receipt,asset=p.ASSET,owner=io.owned,clock=time.monotonic):
 if not io.synthetic(out):
  reg=io.read(io.REG);assert out==io.BASE+'/run' and source==reg['source_path'] and receipt==reg['source_receipt'] and asset==p.ASSET;io.verify();io.assert_launch_permit()
 else:assert io.synthetic(source) and io.synthetic(receipt)
 io.local(out).mkdir();begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),source=source,receipt=receipt,source_SHA256=io.sha(source),receipt_SHA256=io.sha(receipt),asset=asset,deadline_seconds=30));v=p.inspect(io.read(receipt),io.local(source).read_bytes(),asset);io.write(out+'/producer.json',dict(utc=io.now(),value=v));native=None;children=[];complete=True
 if v['eligible_for_new_native']:
  left=30-(clock()-begin);complete=False
  if left>0:
   s=owner([p.CERTUTIL,'-hashfile',str(io.local(source)),'SHA256'],out+'/native_SHA256',min(10,left));io.write(out+'/native_SHA256_supervisor.json',s);children.append('native_SHA256')
   if s['returncode']==0 and not s['timeout'] and s['child_ended']:
    try:native=p.parse_native(io.local(s['stdout_raw']['path']).read_bytes())
    except ValueError:pass
    else:complete=True
 if complete:
  result=p.finish(v,native);edition=None
  if result['retained_bytes_verified']:
   edition=out+'/wcwidth-0.2.13-py2.py3-none-any.whl' if io.synthetic(out) else io.RAW+'/wcwidth-0.2.13-py2.py3-none-any.whl';io.local(edition).parent.mkdir(parents=True,exist_ok=True);io.local(edition).open('xb').write(io.local(source).read_bytes())
  io.write(out+'/result.json',dict(utc=io.now(),value=result,byte_edition=edition))
 seconds=clock()-begin;complete=complete and seconds<=30
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=seconds,complete=complete,children=children,all_owned_children_ended=all(io.read(out+'/'+n+'_supervisor.json')['child_ended'] for n in children),new_requests_archive_parse_install_model_native=0));return complete

if __name__=='__main__':
 reg=io.read(io.REG);print(json.dumps(dict(complete=pipeline(io.BASE+'/run',reg['source_path'],reg['source_receipt']))))
