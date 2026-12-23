from pathlib import Path
import sys,time,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E887_io as io
def command(mode,source,out):return [io.WORKER if mode=='producer' else io.BUNDLED,'-I','-S','-B','-X','utf8','tools/E887_worker.py',mode,source,out+'/'+mode+'.json']
def pipeline(out,source,owner=io.owned,clock=time.monotonic):
 if not io.synthetic(out):assert out==io.BASE+'/run' and source==io.REG;io.verify();io.assert_permit();raw=io.RAW
 else:assert io.synthetic(source);raw=io.read(source)['raw']
 from tools.E887_preflight import layout
 layout(out,raw)
 io.local(out).mkdir();io.local(raw).mkdir();begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),source=source,source_SHA256=io.sha(source),deadline_seconds=1200,raw_root=raw));children=[];complete=True
 reference_begin=None
 for mode,cap in [('producer',900),('reference',60)]:
  left=1200-(clock()-begin)
  if left<=0:complete=False;break
  if mode=='reference':reference_begin=clock()
  stem=out+'/'+mode;s=owner(command(mode,source,out),stem,min(cap,left));io.write(stem+'_supervisor.json',s);children.append(mode)
  if s['returncode']!=0 or s['timeout'] or not s['child_ended'] or not io.local(stem+'.json').is_file():complete=False;break
 if complete and io.read(out+'/reference.json')['value']['eligible_for_native']:
  r=io.read(source) if source==io.REG else io.read(source)['reg'];c=io.read(out+'/reference.json')['value'];left=min(1200-(clock()-begin),180-(clock()-reference_begin))
  if left<=0:complete=False
  else:
   s=owner([r['native']['path'],'-hashfile',str(io.local(c['body_path'])),'SHA256'],out+'/native_SHA256',min(120,left));io.write(out+'/native_SHA256_supervisor.json',s);children.append('native_SHA256');complete=s['child_ended'] and not s['timeout'] and s['returncode']==0
 seconds=clock()-begin;complete=complete and seconds<=1200
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=seconds,complete=complete,children=children,all_owned_children_ended=all(io.read(out+'/'+m+'_supervisor.json')['child_ended'] for m in children),deserialization_target_imports_model_control_images_native=0));return complete
if __name__=='__main__':print(json.dumps(dict(complete=pipeline(io.BASE+'/run',io.REG))))
