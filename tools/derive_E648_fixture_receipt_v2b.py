from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
changes=[('tools/run_E648_loop_qualification_v2.py','tools/run_E648_loop_qualification_v2b.py',"code=load('data/metadata/E648_code_freeze.json')","code=load('data/metadata/E648_budget_v2_freeze.json')"),('tools/verify_E648_loop_qualification_v2.py','tools/verify_E648_loop_qualification_v2b.py','fixtures=59','fixtures=70')]
b={};receipts=[]
for a,z,old,new in changes:
    t=Path(a).read_text(encoding='utf8');assert t.count(old)==1;target=Path(z);assert not target.exists();target.write_text(t.replace(old,new),encoding='utf8');b[a]=sha(a);b[z]=sha(z);receipts.append(dict(source=a,destination=z,old=old,new=new))
p=Path('data/metadata/E648_fixture_receipt_amendment_v2b.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),before_any_v2_bulk=True,reason='Static preflight finds copied v2worker still reads old59fixture module list and audit display still59; use new70fixture freeze and report70. Preserve v2files unchanged.',bindings=b,changes=receipts))
