from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_E784_pipeline import supervise,write,BUNDLED
s=supervise([BUNDLED,'-X','utf8',str(R/'tools/audit_E784_render.py')],60);write('logs/E784_render_audit_supervisor_v2.json',s)
print(json.dumps(s));assert not s['timeout'] and s.get('returncode')==0
