from pathlib import Path
import sys,subprocess,base64,hashlib,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
freeze=read('data/metadata/E1052_code_freeze.json');q=read('data/metadata/E1052_qualification.json')
allowed={
 'results/E1052/v1/qualification/v1/A_ledger_truncation/run/A_ledger.json':(12,'trailing whitespace'),
 'results/E1052/v1/qualification/v1/B_ledger_truncation/run/B_ledger.json':(12,'trailing whitespace'),
 'results/E1052/v1/qualification/v1/exact_raw/raw.json':(1,'trailing whitespace'),
 'results/E1052/v1/qualification/v1/over_raw/raw.json':(1,'trailing whitespace')}
bound={}
for path in allowed:
 h=freeze['bindings'][path];assert q['bindings'][path]==h==sha(path);v=subprocess.run(['git','cat-file','blob',':'+path],cwd=R,capture_output=True,check=True);assert hashlib.sha256(v.stdout).hexdigest()==h and v.stdout==(R/path).read_bytes();bound[path]=h
v=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);capture='data/metadata/E1052_private_frozen_fixture_lint_capture.json';write(capture,dict(utc=now(),human_closed_diagnostics=True,stdout_base64=base64.b64encode(v.stdout).decode(),stderr_base64=base64.b64encode(v.stderr).decode(),returncode=v.returncode));assert v.returncode==2;issues={}
for line in v.stdout.splitlines():
 if not line or line.startswith(b'+'):continue
 m=re.fullmatch(rb'([^:]+):([0-9]+): (trailing whitespace|new blank line at EOF|space before tab in indent)\.',line);assert m is not None;path=m[1].decode('utf8');assert path not in issues;issues[path]=(int(m[2]),m[3].decode())
assert issues==allowed
write('data/metadata/E1052_frozen_fixture_lint_note.json',dict(utc=now(),status='PASS_ALL_OTHER_STAGED_TEXT',exceptions=4,exact_owned_cap_or_truncation_fixture_bindings=bound,issues={p:dict(line=n,kind=k)for p,(n,k)in allowed.items()},freeze_worktree_index_exact=True,original_standard_lint_capture='data/metadata/E1052_release_text_lint_capture.json',original_standard_lint_capture_SHA256=sha('data/metadata/E1052_release_text_lint_capture.json'),private_capture=capture,private_capture_SHA256=sha(capture),no_fixture_or_source_bytes_trimmed=True,no_global_lint_attributes_changed=True,actual_managed_source_calls=0,checker_SHA256=sha('tools/check_E1052_frozen_fixture_lint_OP.py')))
print('E1052 private release lint PASS for all other text; four exact frozen OWNED cap/truncation fixtures preserved, no source bytes changed.')
