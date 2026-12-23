"""ACTUAL one-source acquisition outer; reserve BUILD until release/intent."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E977_io as io
def launch(config,synthetic=False,fault=''):
 before=io.sha(config);c=io.read(config);assert set(c)=={'version','out','fixture_case_path'}and c['version']=='E977_REQUEST_CONFIG_V1'
 if synthetic:
  assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [config,c['out'],c['fixture_case_path']]);assert not io.local(c['out']).exists();io.local(c['out']).mkdir();cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E977_fixture_source_worker.py',c['fixture_case_path'],c['out']]
 else:io.permit();io.guard('OP_E977_authorize_call_v1');assert config==io.BASE+'/request_config.json'and c==dict(version='E977_REQUEST_CONFIG_V1',out=io.BASE+'/raw',fixture_case_path=None)and io.local(c['out']).is_dir()and not list(io.local(c['out']).iterdir());cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E977_request.py']
 limit=20
 if fault:assert synthetic and fault in ['failure','missing','deadline'];cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E977_control_worker.py',fault];limit=.1 if fault=='deadline'else 20
 stem=config.removesuffix('.json')+'_controller';t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);assert io.sha(config)==before and t['child_ended']and t['returncode']==0 and not t['timeout']and io.local(c['out']+'/packet.json').is_file();p=io.read(c['out']+'/packet.json');assert p['creator_pid']==t['child_pid']and p['parent_pid']==t['parent_pid'];return p
if __name__=='__main__':
 if len(sys.argv)>1:assert len(sys.argv)in [3,4]and sys.argv[1]=='--owned';launch(sys.argv[2],True,sys.argv[3]if len(sys.argv)==4 else'')
 else:launch(io.BASE+'/request_config.json')
 print('E977 single-source acquisition outer ended; packet status does not establish work identity.')
