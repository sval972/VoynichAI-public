"""Private zero-exception Git lint for OP014 local preparation."""
from pathlib import Path
import sys,re,subprocess,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
phase=sys.argv[1];assert len(sys.argv)==2 and re.fullmatch('[a-z_0-9]+',phase)
v=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);p='data/metadata/OP014_'+phase+'_text_lint_capture.json';write(p,dict(utc=now(),human_closed_diagnostics=True,stdout_base64=base64.b64encode(v.stdout).decode(),stderr_base64=base64.b64encode(v.stderr).decode(),returncode=v.returncode));assert v.returncode==0 and not v.stdout
write(p.replace('_capture.json','_note.json'),dict(utc=now(),status='PASS',exceptions=0,private_capture_SHA256=sha(p),checker_SHA256=sha('tools/check_OP014_staged_lint_OP.py')));print('OP014',phase,'private staged lint PASS; no exceptions or raw diagnostics displayed.')
