import subprocess,sys,os
from pathlib import Path
root=Path.cwd();os.environ['TEMP']=os.environ['TMP']=str(root/'tmp/E097');Path(os.environ['TEMP']).mkdir(exist_ok=True)
for v in ['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']:
 for arm in ['U','O','ORACLE','ROTATE_U']:
  for family in ['ALL','LENGTH']:
   subprocess.run([sys.executable,'-u','tools/run_selected_key_order.py',v,arm,family],cwd=root,check=True,timeout=300)
   assert sum(p.stat().st_size for p in (root/'results/E097/v1').rglob('*') if p.is_file())<200_000_000
