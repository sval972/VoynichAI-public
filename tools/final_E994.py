from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E994_io_v2 as io
io.permit();stem=io.BASE+'/audit_v2';t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/audit_E994_v2.py'],stem,180);io.write(stem+'_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout']
for label in ['stdout','stderr']:
 d=t[label+'_raw'];assert io.sha(d['path'])==d['sha256']and io.local(d['path']).stat().st_size==d['bytes']
a=io.read(io.BASE+'/independent_audit.json');assert a['audit_edition']==2 and a['pid']==t['child_pid']and a['parent_pid']==t['parent_pid']
print('E994 separate final documentation auditv2complete; original failed audit/qualification untouched.')
