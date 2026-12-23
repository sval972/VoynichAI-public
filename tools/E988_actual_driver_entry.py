from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E988_io as io
from tools.E988_driver import run
io.permit();c=io.read(io.BASE+'/final_config.json');assert c==dict(version='E988_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json')
s=io.read(io.SOURCE);root=io.local(s['private_root']);assert not root.exists();root.mkdir()
io.write(s['private_root']+'/ownership.json',dict(scope='E988',utc=io.now(),creator_pid=os.getpid(),parent_pid=os.getppid(),local_only_numerical_artifacts_no_source_copies=True))
run(c['source'],c['out'],c['dest'])
