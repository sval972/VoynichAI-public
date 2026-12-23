from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E998_io as io
def launch(config,synthetic=False,fault=''):
 before=io.sha(config);c=io.read(config);assert set(c)=={'version','source','out','dest'}and c['version']=='E998_IMMUTABLE_OUTER_V1'
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [config,c['source'],c['out'],c['dest']])
 else:
  from tools.E998_order import require_completed_launch
  require_completed_launch();io.permit();assert config==io.BASE+'/final_config.json'and c==dict(version='E998_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json')and not fault
 assert io.local(c['source']).is_file()and not io.local(c['out']).exists()and not io.local(c['dest']).exists();cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E998_driver.py',c['source'],c['out'],c['dest']]if synthetic else[io.WORKER,'-I','-S','-B','-X','utf8','tools/E998_actual_driver_entry.py'];limit=60 if synthetic else 720
 if fault:assert synthetic and fault in ['failure','missing','deadline'];cmd=[io.WORKER,'-I','-S','-B','-c',{'failure':'raise SystemExit(7)','missing':'pass','deadline':'import time;time.sleep(10)'}[fault]];limit=.1 if fault=='deadline'else 20
 stem=config.removesuffix('.json')+'_controller';t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);assert io.sha(config)==before and t['returncode']==0 and t['child_ended']and not t['timeout']and io.local(c['dest']).is_file();v=io.read(c['dest']);assert v['all_owned_children_ended'];return v
if __name__=='__main__':
 if len(sys.argv)>1:assert len(sys.argv)in [3,4]and sys.argv[1]=='--owned';launch(sys.argv[2],True,sys.argv[3]if len(sys.argv)==4 else'')
 else:launch(io.BASE+'/final_config.json')
 print('E998 exact immutable-config outer complete; no source text or coordinates human displayed.')
