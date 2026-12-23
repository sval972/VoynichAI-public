"""Private staged lint with distinct bounded operational phase names."""
from pathlib import Path
import sys,re,subprocess,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
scope,phase=sys.argv[1:];assert re.fullmatch('OP[0-9]{3}',scope)and re.fullmatch('[a-z_0-9]{1,32}',phase)
v=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);path='data/metadata/'+scope+'_'+phase+'_private_lint_capture.json'
write(path,dict(utc=now(),returncode=v.returncode,stdout_base64=base64.b64encode(v.stdout).decode(),stderr_base64=base64.b64encode(v.stderr).decode(),diagnostics_human_closed=True));assert v.returncode==0 and not v.stdout
write(path.replace('_capture.json','_note.json'),dict(utc=now(),status='PASS',exceptions=0,capture_SHA256=sha(path),checker_SHA256=sha('tools/lint_operational_scope_OP_v2.py')));print(scope,phase,'private lint PASS; zero exceptions.')
