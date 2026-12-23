import subprocess,sys
from pathlib import Path
root=Path.cwd()
for v in ['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']:
 for arm in ['NATURAL','NULL0','NULL1']:
  for family in ['ALL','LENGTH']:
   assert (root/'results/E098/v1'/f'{v}_{arm}_{family}'/'completed.json').exists()
   subprocess.run([sys.executable,'-u','tools/verify_redistributed_order.py',v,arm,family],cwd=root,check=True,timeout=300)
subprocess.run([sys.executable,'-u','tools/verify_redistributed_order.py','final'],cwd=root,check=True,timeout=120)
