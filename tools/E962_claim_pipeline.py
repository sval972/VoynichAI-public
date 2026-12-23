from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
from tools.E962_claim_entry import prepare
def run(static,synthetic=False,fault=''):
 before=io.sha(static);c=prepare(static,synthetic);cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E962_driver.py','synthetic'if synthetic else'actual','claims',c['runtime_config_path'],c['out'],c['dest']];limit=60
 if fault:assert synthetic and fault in ['failure','missing','deadline'];cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E962_control_worker.py',fault];limit=.1 if fault=='deadline'else 20
 stem=static.removesuffix('.json')+'_controller';t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);assert io.sha(static)==before and t['child_ended']and t['returncode']==0 and not t['timeout']and io.local(c['dest']).is_file();a=io.read(c['dest']);assert a['all_owned_children_ended'];return a
