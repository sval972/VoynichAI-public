from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E976_io as io
from tools.E976_claim_entry import prepare
def launch(static,synthetic=False,fault=''):
 before=io.sha(static);c=prepare(static,synthetic=synthetic)
 stem=static.removesuffix('.json')+'_controller';cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E976_driver.py','synthetic'if synthetic else'actual','claims',c['runtime_config_path'],c['out'],c['dest']];limit=60
 if fault:
  assert synthetic and fault in ['failure','missing','deadline'];cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E976_control_worker.py',fault];limit=.1 if fault=='deadline'else 20
 t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);assert io.sha(static)==before and t['child_ended']and t['returncode']==0 and not t['timeout']and io.local(c['dest']).is_file()
 a=io.read(c['dest']);assert a['all_owned_children_ended'];return a
if __name__=='__main__':
 if len(sys.argv)>1:
  assert len(sys.argv)in [3,4]and sys.argv[1]=='--owned';launch(sys.argv[2],synthetic=True,fault=sys.argv[3]if len(sys.argv)==4 else'')
 else:launch(io.BASE+'/claim_entry_config.json')
 print('E976 claim assembly and independent final ended; no new source view or data admission.')
