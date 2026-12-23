"""ACTUAL repository frame preparation after launch permit; not pre-freeze build."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E960_io as io
def launch(config,fixture=False,fault=''):
 before=io.sha(config);c=io.read(config)
 if fixture:assert io.local(config).is_relative_to(R/(io.BASE+'/qualification'))and c['mode']=='qualification'and io.local(c['out']).is_relative_to(R/(io.BASE+'/qualification'))
 else:io.permit();assert config==io.BASE+'/frame_config.json'and c['mode']=='actual'and c['out']==io.BASE+'/raw'and not fault
 assert not io.local(c['out']).exists();command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E960_prepare_frame.py',config];limit=60
 if fault:
  assert fixture and fault in ['failure','missing','deadline'];command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E960_control_worker.py',fault];limit=.1 if fault=='deadline'else 20
 stem=config.removesuffix('.json')+'_controller';t=io.owned(command,stem,limit);io.write(stem+'_terminal.json',t);assert io.sha(config)==before and t['returncode']==0 and t['child_ended']and not t['timeout']and io.local(c['out']+'/frame.json').is_file();return io.read(c['out']+'/frame.json')
if __name__=='__main__':
 if len(sys.argv)>1:
  assert len(sys.argv)in [3,4]and sys.argv[1]=='--owned-config';launch(sys.argv[2],True,sys.argv[3]if len(sys.argv)==4 else'')
 else:launch(io.BASE+'/frame_config.json')
 print('E960 bounded frame preparation outer ended.')
