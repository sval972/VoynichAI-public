from pathlib import Path
import sys,json,hashlib,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E986_io import read,write,sha,now
f=read('data/metadata/E986_code_freeze.json')
receipt=read('logs/operational_lint/E986_release_v1/receipt.json')
paths=[f'results/E986/v1/qualification/core/case_{n}/explicit_altered_owned_source.bin'for n in ['044','045']]
assert receipt['returncode']==2 and receipt['issue_count']==2 and receipt['paths']==paths
records={}
for p,n in zip(paths,[1048576,1048577]):
 b=(R/p).read_bytes();assert len(b)==n and b.endswith(b' ')
 assert sha(p)==f['bindings'][p]
 assert subprocess.run(['git','show','HEAD:'+p],cwd=R,capture_output=True,check=True).stdout==b
 records[p]=dict(bytes=len(b),sha256=sha(p),purpose='Owned JSON entity-cap fixture padded with ASCII spaces; exact original bytes preserved')
v=dict(utc=now(),status='VERIFIED_ONLY_TWO_OWNED_PADDING_EXCEPTIONS',bindings=records,lint_receipt='logs/operational_lint/E986_release_v1/receipt.json',lint_receipt_SHA256=sha('logs/operational_lint/E986_release_v1/receipt.json'),release_committed_before_lint_failure_handled=True,correction='Record additive exception before actual source launch; no amend, trimming, fixture or frozen implementation change',no_actual_source_interpretation=True)
write('data/metadata/E986_owned_padding_note.json',v)
print(json.dumps(dict(status=v['status'],exceptions=len(records),source_analysis_not_started=True)))
