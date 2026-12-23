import subprocess,sys
from pathlib import Path
for source in ['IT_EVA','IT_STA','ZL_EVA','ZL_STA','LA','EN']:
 for fold in range(5):
  subprocess.run([sys.executable,'-u','tools/run_conditional_targets.py',source,str(fold)],check=True,timeout=300)
  assert sum(p.stat().st_size for p in Path('results/E104/v1').rglob('*') if p.is_file())<100_000_000
