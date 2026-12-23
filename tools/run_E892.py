from pathlib import Path
import sys,time,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E892_io as io
def command(mode,source,out):return [io.BUNDLED,'-I','-S','-B','-X','utf8','tools/E892_worker.py',mode,source,out+'/'+mode+'.json']
def pipeline(out,source,owner=io.owned,clock=time.monotonic):
 if not io.synthetic(out):
  assert out==io.BASE+'/run' and source==io.REG;io.verify();io.assert_permit();assert io.local(out).parent.is_dir() and not io.local(out).exists() and not (io.R/'cache/E892').exists()
 else:assert io.synthetic(source)
 io.local(out).mkdir();begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),source=source,source_SHA256=io.sha(source),deadline_seconds=420));children=[];complete=True
 for mode in ['producer','reference']:
  left=420-(clock()-begin)
  if left<=0:complete=False;break
  stem=out+'/'+mode;s=owner(command(mode,source,out),stem,min(180,left));io.write(stem+'_supervisor.json',s);children.append(mode)
  if s['returncode']!=0 or s['timeout'] or not s['child_ended'] or not io.local(stem+'.json').is_file():complete=False;break
 seconds=clock()-begin;complete=complete and seconds<=420;io.write(out+'/summary.json',dict(utc=io.now(),seconds=seconds,complete=complete,children=children,all_owned_children_ended=all(io.read(out+'/'+m+'_supervisor.json')['child_ended'] for m in children),forward_control_images_native_or_holdout_use=0));return complete
if __name__=='__main__':print(json.dumps(dict(complete=pipeline(io.BASE+'/run',io.REG))))
