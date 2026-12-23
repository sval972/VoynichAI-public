from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E959_io as io
def launch(config,fixture=False,fault=''):
 before=io.sha(config);c=io.read(config);assert set(c)=={'version','source','out','dest'}and c['version']=='E959_IMMUTABLE_OUTER_V1'and all(type(c[k])is str for k in ['source','out','dest'])
 if fixture:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [config,c['source'],c['out'],c['dest']])
 else:
  io.permit();assert config==io.BASE+'/final_config.json'and not fault and c==dict(version='E959_IMMUTABLE_OUTER_V1',source='data/metadata/E959_main_spec.json',out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json')
 assert io.local(c['source']).is_file()and not io.local(c['out']).exists()and not io.local(c['dest']).exists();cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E959_driver.py',c['source'],c['out'],c['dest'],'qualification'if fixture else'actual'];limit=180
 if fault:
  assert fixture and fault in ['failure','missing','deadline'];cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E959_control_worker.py',fault];limit=.1 if fault=='deadline'else 20
 stem=config.removesuffix('.json')+'_controller';t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);assert io.sha(config)==before and t['child_ended']and t['returncode']==0 and not t['timeout']and io.local(c['dest']).is_file();a=io.read(c['dest']);assert a['all_owned_children_ended'];return a
if __name__=='__main__':
 if len(sys.argv)>1:
  assert len(sys.argv)in [3,4]and sys.argv[1]=='--owned-config';launch(sys.argv[2],True,sys.argv[3]if len(sys.argv)==4 else'')
 else:launch(io.BASE+'/final_config.json')
 print('E959 exact immutable-config outer ended; no native/source admission.')
