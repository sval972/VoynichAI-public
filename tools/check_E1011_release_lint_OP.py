from pathlib import Path
import sys,subprocess,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
allowed=['results/E1011/v1/qualification/v2/process/5/run/A_ledger.jsonl','results/E1011/v1/qualification/v2/process/14/run/B_ledger.jsonl']
freeze=read('data/metadata/E1011_code_freeze.json');checks=[]
for p in allowed:
 assert sha(p)==freeze['bindings'][p];blob=subprocess.run(['git','show',':'+p],cwd=R,capture_output=True,check=True).stdout;assert blob==(R/p).read_bytes() and blob.endswith(b'\n ')
 checks.append(dict(path=p,SHA256=sha(p),exception='Owned ledger_mutation control intentionally appends one space; frozen bytes preserved'))
v=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);raw=v.stdout+v.stderr
for line in raw.decode('utf8').splitlines():
 if line=='+ ':continue
 assert any(line==p+':9: '+message for p in allowed for message in ['trailing whitespace.','new blank line at EOF.']),line
assert v.returncode==1 and len(raw.decode().splitlines())==6
write('logs/git_checks/E1011_release_lint_capture_v1.json',dict(utc=now(),returncode=v.returncode,stdout_base64=base64.b64encode(v.stdout).decode(),stderr_base64=base64.b64encode(v.stderr).decode()))
write('data/metadata/E1011_release_preserved_fixture_lint_note.json',dict(utc=now(),status='PASS_WITH_EXACT_FROZEN_OWNED_FAULT_EXCEPTIONS',exceptions=checks,all_other_staged_paths_clean=True,scientific_code_and_source_unchanged=True))
print('E1011 release lint passes except two exact frozen deliberately corrupted owned ledgers; no bytes edited.')
