from pathlib import Path
import sys,time,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E861_io as io

def command(mode,source,out):return [io.BUNDLED if mode=='producer' else io.WORKER,'-I','-S','-B','-X','utf8','tools/E861_worker.py',mode,source,out]

def pipeline(out,source,owner=io.owned,clock=time.monotonic):
 if not io.synthetic(out):assert out==io.BASE+'/run' and source=='data/metadata/E861_synthetic_inputs.json';io.verify();io.assert_launch_permit()
 else:assert io.synthetic(source)
 io.local(out).mkdir();begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),source=source,source_sha256=io.sha(source),deadline_seconds=300));children=[];complete=True;result_hashes={}
 for mode in ['producer','reference']:
  left=300-(clock()-begin)
  if left<=0:complete=False;break
  stem=out+'/'+mode;s=owner(command(mode,source,stem+'.json'),stem,min(120,left));io.write(stem+'_supervisor.json',s);children.append(mode)
  if s['returncode']!=0 or s['timeout'] or not s['child_ended'] or not io.local(stem+'.json').is_file():complete=False;break
  result_hashes[mode]=io.sha(stem+'.json')
 seconds=clock()-begin;complete=complete and seconds<=300
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=seconds,complete=complete,children=children,result_hashes=result_hashes,all_owned_children_ended=all(io.read(out+'/'+n+'_supervisor.json')['child_ended'] for n in children),install_network_openclip_weights_model_native=0));return complete
if __name__=='__main__':print(json.dumps(dict(complete=pipeline(io.BASE+'/run','data/metadata/E861_synthetic_inputs.json'))))
