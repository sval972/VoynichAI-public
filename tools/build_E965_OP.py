"""ACTUAL source-window construction after the sole open; not pre-source code build."""
from pathlib import Path
import sys
from datetime import datetime
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E965_io as io
def launch(config,out,dest,synthetic=False,fault=''):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [config,out,dest])
 else:
  io.permit();assert config==io.BASE+'/window_config.json'and out==io.BASE+'/window'and dest==io.BASE+'/window_audit.json'
  g=io.guard('OP_E965_authorize_call_v1');i=io.read(io.BASE+'/tool_intent.json');plan=io.read('data/metadata/E965_tool_plan.json');e=io.read(io.BASE+'/raw/0.json')
  assert i['exact_args']==plan['calls'][0]==e['call_args']and i['tool_plan_SHA256']==io.sha('data/metadata/E965_tool_plan.json')and sorted(p.name for p in io.local(io.BASE+'/raw').iterdir())==['0.json']
  assert datetime.fromisoformat(e['started_utc'].replace('Z','+00:00'))>datetime.fromisoformat(g['finished_utc'])
 before=io.sha(config);assert not io.local(out).exists()and not io.local(dest).exists()
 stem=config.removesuffix('.json')+'_controller';cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E965_driver.py','synthetic'if synthetic else'actual','window',config,out,dest];limit=60
 if fault:
  assert synthetic and fault in ['failure','missing','deadline'];cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E965_control_worker.py',fault];limit=.1 if fault=='deadline'else 20
 t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);assert io.sha(config)==before and t['child_ended']and t['returncode']==0 and not t['timeout']and io.local(dest).is_file()
 a=io.read(dest);assert a['all_owned_children_ended']
 if not synthetic and not a['window_ready']:
  from tools.E965_driver import conditional_final
  conditional_final(dest,io.BASE+'/independent_audit.json')
 return a
if __name__=='__main__':
 if len(sys.argv)>1:
  assert len(sys.argv)in [5,6]and sys.argv[1]=='--owned';launch(*sys.argv[2:5],synthetic=True,fault=sys.argv[5]if len(sys.argv)==6 else'')
 else:launch(io.BASE+'/window_config.json',io.BASE+'/window',io.BASE+'/window_audit.json')
 print('E965 bounded common window construction ended; source body not humanread yet.')
