from pathlib import Path
import sys,subprocess,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP009_io as io
phase=sys.argv[1];assert phase in ['release','completion'];v=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True)
path='data/metadata/OP009_'+phase+'_private_lint_capture.json';io.write(path,dict(utc=io.now(),returncode=v.returncode,stdout_base64=base64.b64encode(v.stdout).decode(),stderr_base64=base64.b64encode(v.stderr).decode(),diagnostics_human_closed=True));assert v.returncode==0 and not v.stdout
io.write(path.replace('_capture.json','_note.json'),dict(utc=io.now(),status='PASS',exceptions=0,capture_SHA256=io.sha(path)));print('OP009 private staged lint PASS; no exceptions.')
