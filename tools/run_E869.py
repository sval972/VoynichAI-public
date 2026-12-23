from pathlib import Path
import sys,time,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E869_io as io
from tools.E841_io import BUNDLED
from tools.E869_inputs import inputs,confined

def command(mode,source,out):
 return [io.WORKER,'-I','-S','-B','-X','utf8','tools/E869_writer.py',source,out+'/writer.json'] if mode=='writer' else [BUNDLED,'-I','-S','-B','-X','utf8','tools/E869_reference_worker.py',source,out+'/writer.json',out+'/reference.json']

def pipeline(out,source,owner=io.owned,clock=time.monotonic):
 if not io.synthetic(out):assert out==io.BASE+'/run' and source==io.REG;io.verify();io.assert_launch_permit()
 else:assert io.synthetic(source)
 data=inputs(source,io.BASE,io.REG);root,site=confined(data,io.BASE,io.synthetic(out))
 if not io.synthetic(out):assert not root.exists(),'exclusive actual root required before worker'
 io.local(out).mkdir();begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),source=source,source_SHA256=io.sha(source),overlay_root=data['overlay_root'],overlay_site=data['overlay_site'],root_absent_at_start=not root.exists(),deadline_seconds=180));children=[];complete=True
 for mode,cap in [('writer',60),('reference',30)]:
  left=180-(clock()-begin)
  if left<=0:complete=False;break
  stem=out+'/'+mode;s=owner(command(mode,source,out),stem,min(cap,left));io.write(stem+'_supervisor.json',s);children.append(mode)
  if s['returncode']!=0 or s['timeout'] or not s['child_ended'] or not io.local(stem+'.json').is_file():complete=False;break
 seconds=clock()-begin;complete=complete and seconds<=180
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=seconds,complete=complete,children=children,all_owned_children_ended=all(io.read(out+'/'+n+'_supervisor.json')['child_ended'] for n in children),target_execution_requests_resolver_existing_environment_mutation=0));return complete

if __name__=='__main__':print(json.dumps(dict(complete=pipeline(io.BASE+'/run',io.REG))))
