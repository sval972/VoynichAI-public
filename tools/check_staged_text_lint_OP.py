"""Capture all Git lint diagnostics privately; no whitespace exceptions."""
from pathlib import Path
import sys,re,subprocess,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
scope,phase=sys.argv[1:];assert re.fullmatch('E[0-9]+',scope) and re.fullmatch('[a-z_0-9]+',phase)
v=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True)
p='data/metadata/'+scope+'_'+phase+'_text_lint_capture.json';write(p,dict(utc=now(),human_closed_diagnostics=True,stdout_base64=base64.b64encode(v.stdout).decode(),stderr_base64=base64.b64encode(v.stderr).decode(),returncode=v.returncode));assert v.returncode==0 and not v.stdout
write(p.replace('_capture.json','_note.json'),dict(utc=now(),status='PASS',exceptions=0,private_capture_SHA256=sha(p),checker_SHA256=sha('tools/check_staged_text_lint_OP.py')))
print(scope,phase,'private text lint PASS; zero exceptions, no raw diagnostics displayed.')
