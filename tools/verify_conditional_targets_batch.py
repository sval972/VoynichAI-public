import sys,subprocess
for source in ['IT_EVA','IT_STA','ZL_EVA','ZL_STA','LA','EN']:
 for fold in range(5):subprocess.run([sys.executable,'-u','tools/verify_conditional_targets.py',source,str(fold)],check=True,timeout=300)
subprocess.run([sys.executable,'-u','tools/verify_conditional_targets.py','final'],check=True,timeout=300)
