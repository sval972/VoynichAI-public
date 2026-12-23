import subprocess,sys
for view in ['EN_LETTERS','HE_FINAL']:
 for condition in ['NATURAL','K1_S0','K1_S1','K2_S0','K2_S1','K4_S0','K4_S1','K8_S0','K8_S1']:
  for family in ['ALL','LENGTH']:subprocess.run([sys.executable,'-u','tools/verify_local_fragments.py',view,condition,family],check=True,timeout=300)
subprocess.run([sys.executable,'-u','tools/verify_local_fragments.py','final'],check=True,timeout=300)
