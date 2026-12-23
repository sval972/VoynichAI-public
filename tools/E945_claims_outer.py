from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E945_io as io
io.permit();io.guard('OP_E945_window_v1');a=io.read(io.BASE+'/window_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['window_ready'];ret=io.BASE+'/reading/return.json';assert io.read(ret)['status']=='COMPLETE_WINDOW'
io.write(io.BASE+'/claim_config.json',dict(window_audit_path=io.BASE+'/window_audit.json',window_audit_SHA256=io.sha(io.BASE+'/window_audit.json'),reading_intent_path=io.BASE+'/reading/intent.json',reading_return_path=ret,reading_return_SHA256=io.sha(ret),frame_paths={x['role']:x['result']for x in a['actors']},ledger_path=io.BASE+'/human_claim_ledger.json'))
t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E945_driver.py','claims'],io.BASE+'/claims_controller',60);io.write(io.BASE+'/claims_controller_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'];print('E945 independent claim checks and full final ended; no new source read or dataadmission.')
