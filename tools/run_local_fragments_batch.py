import subprocess,sys
from pathlib import Path
root=Path.cwd();sys.path.insert(0,str(root))
from src.statistics.local_fragments import VIEWS,CONDITIONS,FAMILIES
for view in VIEWS:
 for condition in CONDITIONS:
  for family in FAMILIES:
   subprocess.run([sys.executable,'-u','tools/run_local_fragments.py',view,condition,family],check=True,timeout=300)
   assert sum(p.stat().st_size for p in (root/'results/E101/v1').rglob('*') if p.is_file())<250_000_000
