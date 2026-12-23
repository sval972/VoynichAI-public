"""Same immutable-config outer entry for actual and strictly owned qualification."""
from pathlib import Path
import sys
from datetime import datetime
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E961_io as io
from tools.E844_io import owned,WORKER

def launch(config,fixture=False,fault=''):
 before=io.sha(config);c=io.read(config)
 assert set(c)=={'version','source','out','dest'}and c['version']=='E961_IMMUTABLE_OUTER_V1'
 assert all(type(c[k])is str and io.local(c[k]).is_relative_to(R)for k in ['source','out','dest'])
 if fixture:
  assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [config,c['source'],c['out'],c['dest']])
 else:
  assert not fault and config==io.BASE+'/final_config.json'
  assert c==dict(version='E961_IMMUTABLE_OUTER_V1',source=io.BASE+'/raw/0.json',out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json')
 assert io.local(c['source']).is_file()and not io.local(c['out']).exists()and not io.local(c['dest']).exists()
 command=[WORKER,'-I','-S','-B','-X','utf8','tools/E961_driver.py',c['source'],c['out'],c['dest']]if fixture else [WORKER,'-I','-S','-B','-X','utf8','tools/E961_actual_driver_entry.py']
 limit=60
 if fault:
  assert fixture and fault in ['failure','missing','deadline'];command=[WORKER,'-I','-S','-B','-c',{'failure':'raise SystemExit(7)','missing':'pass','deadline':'import time;time.sleep(5)'}[fault]];limit=.1 if fault=='deadline'else 20
 stem=config.removesuffix('.json')+'_controller'
 t=owned(command,stem,limit);io.write(stem+'_terminal.json',t)
 assert io.sha(config)==before and t['child_ended']and not t['timeout']and t['returncode']==0 and io.local(c['dest']).is_file()
 a=io.read(c['dest']);assert a['all_owned_children_ended']and all(io.read(p['terminal'])['child_ended']for p in a['processes'])
 return a

if __name__=='__main__':
 if len(sys.argv)>1:
  assert len(sys.argv)in [3,4]and sys.argv[1]=='--owned-config';a=launch(sys.argv[2],fixture=True,fault=sys.argv[3]if len(sys.argv)==4 else '')
 else:
  io.permit();g=io.guard('OP_E961_authorize_call_v1');i=io.read(io.BASE+'/tool_intent.json');plan=io.read('data/metadata/E961_tool_plan.json')
  assert i['exact_args']==plan['calls'][0]and i['tool_plan_SHA256']==io.sha('data/metadata/E961_tool_plan.json')
  source=io.BASE+'/raw/0.json';assert sorted(p.name for p in io.local(io.BASE+'/raw').iterdir())==['0.json']
  e=io.read(source);assert e['call_args']==i['exact_args']and datetime.fromisoformat(e['started_utc'].replace('Z','+00:00'))>datetime.fromisoformat(g['finished_utc'])
  a=launch(io.BASE+'/final_config.json')
 print('E961 exact immutable-config outer ended; no source text displayed.')
