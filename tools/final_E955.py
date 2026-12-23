"""Exact immutable-config outer; actual no tool call or injectable command."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E955_io as io
from tools.E844_io import owned,WORKER
def launch(config,synthetic=False,fault=''):
 before=io.sha(config);c=io.read(config);assert set(c)=={'version','source','out','dest'}and c['version']=='E955_IMMUTABLE_OUTER_V1'
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [config,c['source'],c['out'],c['dest']])
 else:assert not fault and config==io.BASE+'/final_config.json'and c==dict(version='E955_IMMUTABLE_OUTER_V1',source=io.BASE+'/audit_config.json',out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json')
 assert io.local(c['source']).is_file()and not io.local(c['out']).exists()and not io.local(c['dest']).exists()
 cmd=[WORKER,'-I','-S','-B','-X','utf8','tools/E955_driver.py',c['source'],c['out'],c['dest']]if synthetic else[WORKER,'-I','-S','-B','-X','utf8','tools/E955_actual_driver_entry.py'];limit=60
 if fault:
  assert synthetic and fault in ['failure','missing','deadline'];cmd=[WORKER,'-I','-S','-B','-c',{'failure':'raise SystemExit(7)','missing':'pass','deadline':'import time;time.sleep(5)'}[fault]];limit=.1 if fault=='deadline'else 20
 stem=config.removesuffix('.json')+'_controller';t=owned(cmd,stem,limit);io.write(stem+'_terminal.json',t)
 assert io.sha(config)==before and t['child_ended']and t['returncode']==0 and not t['timeout']and io.local(c['dest']).is_file()
 a=io.read(c['dest']);assert a['all_owned_children_ended'];return a
if __name__=='__main__':
 if len(sys.argv)>1:
  assert len(sys.argv)in [3,4]and sys.argv[1]=='--owned-config';launch(sys.argv[2],synthetic=True,fault=sys.argv[3]if len(sys.argv)==4 else'')
 else:io.permit();launch(io.BASE+'/final_config.json')
 print('E955 original immutable outer ended; no native body or statistic displayed.')
