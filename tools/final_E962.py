from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
def launch(config,synthetic=False,fault=''):
 before=io.sha(config);c=io.read(config);assert set(c)=={'source_path'}
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [config,c['source_path']]);out=config.removesuffix('.json')+'_window';dest=config.removesuffix('.json')+'_audit.json'
 else:io.permit();io.guard('OP_E962_build_v1');assert config==io.BASE+'/window_config.json'and c==dict(source_path=io.BASE+'/raw/packet.json');out=io.BASE+'/window';dest=io.BASE+'/window_audit.json'
 assert not io.local(out).exists()and not io.local(dest).exists();cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E962_driver.py','synthetic'if synthetic else'actual','window',config,out,dest];limit=60
 if fault:assert synthetic and fault in ['failure','missing','deadline'];cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E962_control_worker.py',fault];limit=.1 if fault=='deadline'else 20
 stem=config.removesuffix('.json')+'_controller';t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);assert io.sha(config)==before and t['child_ended']and t['returncode']==0 and not t['timeout']and io.local(dest).is_file();a=io.read(dest);assert a['all_owned_children_ended']
 if not synthetic and not a['window_ready']:
  from tools.E962_driver import conditional_final
  conditional_final(dest,io.BASE+'/independent_audit.json')
 return a
if __name__=='__main__':
 if len(sys.argv)>1:assert len(sys.argv)in [3,4]and sys.argv[1]=='--owned';launch(sys.argv[2],True,sys.argv[3]if len(sys.argv)==4 else'')
 else:launch(io.BASE+'/window_config.json')
 print('E962 common raw-HTML window construction ended; not yet humanread.')
