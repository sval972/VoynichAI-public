from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E951_io as io
def drive(command,stem,timeout=180):
 t=io.owned(command,stem,timeout);io.write(stem+'_terminal.json',t);return t
if __name__=='__main__':
 io.permit();t=drive([io.WORKER,'-I','-S','-B','-X','utf8','tools/E951_driver.py'],io.BASE+'/actual_controller',180)
 assert t['returncode']==0 and t['child_ended']and not t['timeout']and io.local(io.BASE+'/independent_audit.json').is_file()
 assert io.read(io.BASE+'/independent_audit.json')['all_owned_children_ended']
 print('E951 original controller ended with complete final; no render or linked data.')
