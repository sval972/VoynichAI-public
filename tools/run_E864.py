from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E864_io as io

def command(mode,source,out):return [io.BUNDLED if mode=='producer' else io.WORKER,'-I','-S','-B','-X','utf8','tools/E864_worker.py',mode,source,out]

def pipeline(out,source,owner=io.owned,clock=time.monotonic):
 if not io.synthetic(out):assert out==io.BASE+'/run' and source==io.read(io.REG)['source_path'];io.verify();io.assert_launch_permit()
 else:assert io.synthetic(source)
 io.local(out).mkdir();begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),source=source,source_sha256=io.sha(source),deadline_seconds=120));children=[];complete=True
 for mode in ['producer','reference']:
  left=120-(clock()-begin)
  if left<=0:complete=False;break
  stem=out+'/'+mode;s=owner(command(mode,source,stem+'.json'),stem,min(30,left));io.write(stem+'_supervisor.json',s);children.append(mode)
  if s['returncode']!=0 or s['timeout'] or not s['child_ended'] or not io.local(stem+'.json').is_file():complete=False;break
 seconds=clock()-begin;complete=complete and seconds<=120
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=seconds,complete=complete,children=children,all_owned_children_ended=all(io.read(out+'/'+n+'_supervisor.json')['child_ended'] for n in children),request_package_bytes_install_model_native=0));return complete
if __name__=='__main__':print(json.dumps(dict(complete=pipeline(io.BASE+'/run',io.read(io.REG)['source_path']))))
