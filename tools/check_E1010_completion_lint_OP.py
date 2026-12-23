from pathlib import Path
import sys,re,subprocess,base64,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
source='results/E1010/report_artifact_manifest.json';bindings=read(source)['hashes'];r=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);assert r.returncode in [0,1,2]and len(r.stdout)+len(r.stderr)<2**20
capture='logs/git_checks/E1010_completion_preserved_source_lint_capture_v1.json';write(capture,dict(utc=now(),returncode=r.returncode,stdout_base64=base64.b64encode(r.stdout).decode(),stderr_base64=base64.b64encode(r.stderr).decode(),fresh_complete_capture=True))
pattern=re.compile(r'(results/E1010/v1/(?:run/[AB]_assets/[0-9]{3}_[01](?:_stdout|_stderr)?\.bin|reading/1/common_ascii\.txt)):[0-9]+: (new blank line at EOF\.|trailing whitespace\.)');paths=set();context=False
for line in r.stdout.decode('utf8').splitlines():
 m=pattern.fullmatch(line)
 if m:paths.add(m.group(1));context=True
 elif not line or context and line.startswith('+'):pass
 else:raise ValueError('Non-source staged lint diagnostic; preserve and inspect, no blanket ignore')
checked={}
for p in sorted(paths):
 raw=(R/p).read_bytes();assert sha(p)==bindings[p];index=subprocess.run(['git','show',':'+p],cwd=R,capture_output=True,check=True).stdout;assert raw==index;checked[p]=sha(p)
clean=subprocess.run(['git','diff','--cached','--check','--','.']+[':(exclude)'+p for p in sorted(paths)],cwd=R,capture_output=True);assert clean.returncode==0
write('data/metadata/E1010_completion_preserved_source_lint_note.json',dict(utc=now(),status='PASS_WITH_EXACT_SEALED_SOURCE_BYTE_EXCEPTIONS',binding_source_SHA256=sha(source),index_worktree_sealed_byte_checks=checked,other_staged_lint_returncode=0,original_source_bytes_and_tracking_unchanged=True,gitattributes_SHA256=sha('.gitattributes'),full_capture=capture));print('E1010 exact sealed source-byte whitespace checks PASS:',len(paths))
