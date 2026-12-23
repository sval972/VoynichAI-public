"""Only the two byte-frozen, deliberately overcap owned JSON fixtures."""
from pathlib import Path
import sys,re,subprocess,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
ALLOWED=['results/E1063/v1/qualification/fixture_55.json','results/E1063/v1/qualification/v2/fixture_55.json']
def parse(raw,validate):
 lines=raw.splitlines();assert len(lines)==4;out=[]
 for offset,p in zip([0,2],ALLOWED):
  match=re.fullmatch(re.escape(p.encode())+rb':([0-9]+): trailing whitespace[.]',lines[offset]);assert match and int(match[1])==1;payload,h=validate(p);assert lines[offset+1]==b'+'+payload;out.append(dict(path=p,line=1,SHA256=h))
 return out
def qualify():
 good=b'\n'.join(p.encode()+b':1: trailing whitespace.\n+OWNED 'for p in ALLOWED)+b'\n';assert len(parse(good,lambda p:(b'OWNED ','OWNED_HASH')))==2;cases=1
 for bad in [b'',good.replace(b':1:',b':2:',1),good.replace(b'fixture_55.json',b'fixture_54.json',1),good.replace(b'trailing whitespace.',b'new blank line at EOF.',1),good.replace(b'+OWNED ',b'+OTHER ',1),good+b'OTHER\n',good.splitlines(keepends=True)[0]]:
  try:parse(bad,lambda p:(b'OWNED ','OWNED_HASH'))
  except Exception:cases+=1
  else:raise AssertionError('unscoped lint exemption')
 write('data/metadata/E1063_fixture_lint_qualification.json',dict(utc=now(),status='PASS',checks=cases,actual_source_requests=0,checker_SHA256=sha('tools/check_E1063_frozen_fixture_lint_OP.py')));print('E1063 exact owned-fixture lint checker qualified; no source request.')
def run(phase):
 assert re.fullmatch('[a-z_0-9]+',phase);q=read('data/metadata/E1063_fixture_lint_qualification.json');assert q['status']=='PASS'and q['checker_SHA256']==sha('tools/check_E1063_frozen_fixture_lint_OP.py');f=read('data/metadata/E1063_code_freeze.json');s=read('data/metadata/E1063_input_spec.json')
 def validate(p):
  payload=local(p).read_bytes();h=sha(p);assert f['bindings'][p]==h and len(payload)==s['body_cap']+1 and payload.endswith(b'} ')and len(payload.splitlines())==1;return payload,h
 original=read('data/metadata/E1063_release_v1_text_lint_capture.json');raw=base64.b64decode(original['stdout_base64']);allowed=parse(raw,validate);v=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);dest='data/metadata/E1063_'+phase+'_fixture_lint_capture.json';write(dest,dict(utc=now(),human_closed_diagnostics=True,stdout_base64=base64.b64encode(v.stdout).decode(),stderr_base64=base64.b64encode(v.stderr).decode(),returncode=v.returncode));assert v.returncode==original['returncode']and v.stdout==raw;assert sha('.gitattributes')==f['bindings']['.gitattributes'];write(dest.replace('_capture.json','_note.json'),dict(utc=now(),status='PASS_EXACT_FROZEN_OWNED_OVERCAP_FIXTURES',exceptions=allowed,private_capture_SHA256=sha(dest),checker_SHA256=sha('tools/check_E1063_frozen_fixture_lint_OP.py'),root_attributes_and_frozen_fixture_bytes_unchanged=True));print('E1063 '+phase+' private lint PASS; exactly2frozen deliberate overcap fixture exceptions.')
if __name__=='__main__':qualify()if sys.argv[1:] ==['QUALIFY']else run(sys.argv[1])
