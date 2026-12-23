"""Owned controller deadline and terminal receipt, preserving missing finals."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E948_io as io
def drive(command,stem,timeout=180):
 receipt=io.owned(command,stem,timeout);io.write(stem+'_terminal.json',receipt);return receipt
if __name__=='__main__':
 io.permit();r=drive([io.WORKER,'-I','-S','-B','-X','utf8','tools/E948_final_driver.py'],io.BASE+'/actual_controller')
 assert r['returncode']==0 and not r['timeout']and r['child_ended']and io.local(io.BASE+'/independent_audit.json').exists()
 a=io.read(io.BASE+'/independent_audit.json');assert a['all_owned_children_ended']
 print('Original E948 controller terminal retained; complete final exists, no repair/rerun.')
