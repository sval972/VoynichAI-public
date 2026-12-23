import sys,subprocess
from pathlib import Path
subprocess.run([sys.executable,'tools/run_source_boundary.py','prepare'],check=True)
for lang in ['LA','EN']:
 subprocess.run([sys.executable,'-u','tools/run_source_boundary.py',lang],check=True,timeout=300)
 assert sum(p.stat().st_size for p in Path('results/E103/v1').rglob('*') if p.is_file())<40_000_000
