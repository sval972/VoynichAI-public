import subprocess,sys
from pathlib import Path
root=Path.cwd()
for v in ['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']:
 for arm in ['U','O','ORACLE','ROTATE_U']:
  for family in ['ALL','LENGTH']:
   p=root/'results/E097/v1'/f'{v}_{arm}_{family}'
   assert (p/'completed.json').exists()
   subprocess.run([sys.executable,'-u','tools/verify_selected_key_order.py',v,arm,family],cwd=root,check=True,timeout=300)
subprocess.run([sys.executable,'-u','tools/verify_selected_key_order.py','final'],cwd=root,check=True,timeout=120)
