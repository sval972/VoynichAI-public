"""Permit only exact frozen owned XML whitespace cases; diagnostics private."""
from pathlib import Path
import sys,subprocess,base64,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
phase=sys.argv[1];assert re.fullmatch('[a-z_0-9]+',phase)
original=read('data/metadata/E1057_release_text_lint_capture.json');raw=base64.b64decode(original['stdout_base64']);lines=raw.splitlines();allowed=[]
for line in lines:
 m=re.fullmatch(rb'(results/E1057/v1/qualification/v[12]/[0-9]+_owned.xml):([0-9]+): (trailing whitespace[.])',line)
 if m:
  p=m[1].decode('ascii');n=int(m[2]);h=sha(p);version='v1'if'/v1/'in p.split('qualification',1)[1]else'v2';q=read('data/metadata/E1057_qualification'+('_v2'if version=='v2'else'')+'.json');assert q['status']=='PASS'and q['bindings'][p]==h;f=read('data/metadata/E1057_code_freeze_v2.json');assert f['bindings'][p]==h
  actual=local(p).read_bytes().splitlines()[n-1];assert actual.endswith((b' ',b'\t'));allowed.append(dict(path=p,line=n,kind='trailing whitespace',SHA256=h))
 else:assert line.startswith(b'+'), 'unexpected diagnostic class'
assert 0<len(allowed)<=16 and len(lines)==2*len(allowed)
v=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);p='data/metadata/E1057_'+phase+'_fixture_lint_capture.json';write(p,dict(utc=now(),stdout_base64=base64.b64encode(v.stdout).decode(),stderr_base64=base64.b64encode(v.stderr).decode(),returncode=v.returncode,human_closed_diagnostics=True));assert v.returncode==original['returncode']and v.stdout==raw
write(p.replace('_capture.json','_note.json'),dict(utc=now(),status='PASS_EXACT_FROZEN_OWNED_XML_EXCEPTIONS',exceptions=allowed,private_capture_SHA256=sha(p),checker_SHA256=sha('tools/check_E1057_frozen_fixture_lint_OP.py'),no_frozen_fixture_or_global_attribute_change=True));print('E1057 '+phase+' lint PASS; '+str(len(allowed))+' exact frozen owned-XML whitespace exceptions, no raw diagnostics displayed.')
