from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E932_io as io
def drive(command,stem,limit=60):
 t=io.owned(command,stem,limit);io.write(stem+'_terminal.json',t);return t
if __name__=='__main__':
 io.permit();t=drive([io.WORKER,'-I','-S','-B','-X','utf8','tools/E932_final_driver.py'],io.BASE+'/actual_controller')
 assert t['returncode']==0 and t['child_ended']and not t['timeout']and io.local(io.BASE+'/independent_audit.json').exists();print('E932 original controller terminal retained; no source view, rerun or backfill.')
