from pathlib import Path
import sys,re,subprocess,hashlib,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
m='results/E1006/report_artifact_manifest.json';bindings=read(m)['hashes'];r=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);assert r.returncode in [0,1,2]and len(r.stdout)+len(r.stderr)<2**20
capture='logs/git_checks/E1006_completion_preserved_bytes_lint_capture_v2.json';write(capture,dict(utc=now(),returncode=r.returncode,stdout_base64=base64.b64encode(r.stdout).decode(),stderr_base64=base64.b64encode(r.stderr).decode(),fresh_operational_capture=True))
header=re.compile(r'(results/E1006/v1/raw/0/headers\.bin):[0-9]+: (new blank line at EOF\.|trailing whitespace\.)');decoded=re.compile(r'(results/E1006/v1/run/[AB]_decoded\.bin):[0-9]+: new blank line at EOF\.');paths=set();context=False
for line in r.stdout.decode().splitlines():
 h=header.fullmatch(line);d=decoded.fullmatch(line)
 if h:paths.add(h.group(1));context=True
 elif d:paths.add(d.group(1));context=False
 elif not line or context and line.startswith('+'):pass
 else:raise ValueError('Unclassified lint; no byte repair')
checked={}
for p in sorted(paths):
 raw=(R/p).read_bytes();assert sha(p)==bindings[p];index=subprocess.run(['git','show',':'+p],cwd=R,capture_output=True,check=True).stdout;assert index==raw
 if p.endswith('_decoded.bin'):assert hashlib.sha256(raw).hexdigest()=='2efb425d9850e7bce985f151dc2ee1f4485e926a3582e08fd879cd28eb0388f5'and raw.endswith(b'\n\n')
 checked[p]=sha(p)
clean=subprocess.run(['git','diff','--cached','--check','--','.']+[':(exclude)'+p for p in sorted(paths)],cwd=R,capture_output=True);assert clean.returncode==0
failed='logs/storage_resume_2026_10_03/OP_E1006_completion_lint_v1_guard.json';assert read(failed)['worker_returncode']==1
write('data/metadata/E1006_completion_preserved_bytes_lint_note_v2.json',dict(utc=now(),status='PASS_WITH_EXACT_SEALED_SOURCE_BYTES',sealed_manifest_SHA256=sha(m),checked_index_worktree_sealed_bytes=checked,other_staged_lint_returncode=0,original_failed_lint_guard_SHA256=sha(failed),original_failed_lint_capture_SHA256=sha('logs/git_checks/E1006_completion_header_lint_capture_v1.json'),fresh_capture=capture,reason='Full source license has original final blank line; retain exact decoded bytes in both witnesses. Header-only v1 correctly refused the non-header diagnostic. No source/science/result/report/tracking change.',gitattributes_SHA256=sha('.gitattributes')))
print('Exact sealed decoded-license/header exceptions PASS; all other staged paths clean.')
