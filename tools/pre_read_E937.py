from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E937_io as io
from tools.E937_verify import acquisition,extraction
def synthetic(source,out,dest):
 assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out,dest])
 v=extraction(source,out);io.write(dest,dict(utc=io.now(),**v,bindings={source:io.sha(source)}))
def actual():
 io.permit();io.guard('OP_E937_pipeline_v1');end=io.read(io.BASE+'/run/outcome.json');source=None
 if end['stage']=='PARTIAL_REQUIRED_REQUEST_ACTOR':v=dict(stage=end['stage'],metadata=None,all_owned_children_ended=end['request_actor_ended'])
 else:
  source=acquisition(io.BASE+'/run',io.RAW)
  v=extraction(io.RAW,io.BASE+'/extraction')if source['eligible']else dict(stage='NOT_READY_SOURCE_ACQUISITION',metadata=None,all_owned_children_ended=True)
 bindings={io.REG:io.sha(io.REG),io.FREEZE:io.sha(io.FREEZE)}
 for folder in [io.BASE+'/run',io.BASE+'/extraction']:
  for p in io.local(folder).rglob('*'):
   if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 if io.local(io.RAW).exists():bindings[io.RAW]=io.sha(io.RAW)
 io.write(io.BASE+'/pre_read_audit.json',dict(utc=io.now(),**v,source=source,bindings=bindings))
 print('E937 independent pre-read metadata audit retained; not yet displayed.')
if __name__=='__main__':
 if len(sys.argv)==1:actual()
 else:synthetic(*sys.argv[1:])
