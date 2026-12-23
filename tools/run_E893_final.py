from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];prefix=R/'cache/E893/final_parent_source_cache';assert not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools import E893_io as io
io.verify();s=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/audit_E893.py'],io.BASE+'/final_child',180);io.write(io.BASE+'/final_supervisor.json',s);assert s['child_ended'] and not s['timeout'] and s['returncode']==0,s['stderr'];print(s['stdout'])
