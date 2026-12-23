from pathlib import Path
import sys,time,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E889_io as io
def command(mode,source,out):return [io.WORKER if mode=='producer' else io.BUNDLED,'-I','-S','-B','-X','utf8','tools/E889_worker.py',mode,source,out+'/'+mode+'.json']
def pipeline(out,source,owner=io.owned,clock=time.monotonic):
 if not io.synthetic(out):
  assert out==io.BASE+'/run' and source==io.REG;io.verify();io.assert_permit();from tools.E889_preflight import layout;layout(out,io.RAW);raw=io.RAW
 else:assert io.synthetic(source);raw=str(Path(io.read(source)['reg']['raw_copy']).parent).replace('\\','/')
 io.local(out).mkdir();io.local(raw).mkdir();begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),source=source,source_SHA256=io.sha(source),deadline_seconds=180,raw_root=raw));children=[];complete=True
 for mode in ['producer','reference']:
  left=180-(clock()-begin)
  if left<=0:complete=False;break
  stem=out+'/'+mode;s=owner(command(mode,source,out),stem,min(60,left));io.write(stem+'_supervisor.json',s);children.append(mode)
  if s['returncode']!=0 or s['timeout'] or not s['child_ended'] or not io.local(stem+'.json').is_file():complete=False;break
 seconds=clock()-begin;complete=complete and seconds<=180;io.write(out+'/summary.json',dict(utc=io.now(),seconds=seconds,complete=complete,children=children,all_owned_children_ended=all(io.read(out+'/'+m+'_supervisor.json')['child_ended'] for m in children),font_parse_glyphs_images_models_native_or_holdouts=0));return complete
if __name__=='__main__':print(json.dumps(dict(complete=pipeline(io.BASE+'/run',io.REG))))
