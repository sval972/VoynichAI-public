from pathlib import Path
import subprocess,sys
root=Path.cwd()
subprocess.run([sys.executable,'tools/run_transition_certificate.py','prepare'],check=True)
for view in ['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']:
 for seed in [0,1]:
  subprocess.run([sys.executable,'-u','tools/run_transition_certificate.py',view,str(seed)],check=True,timeout=180)
  assert sum(p.stat().st_size for p in (root/'results/E102/v1').rglob('*') if p.is_file())<25_000_000
