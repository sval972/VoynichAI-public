from pathlib import Path
import sys,subprocess,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
source='logs/operational_lint/E994_audit_v2_release_v1/receipt.json';r=read(source);capture=r['raw_outputs']['stdout']['path'];assert capture=='logs/operational_lint/E994_audit_v2_release_v1/stdout.bin'and sha(capture)==r['raw_outputs']['stdout']['sha256'];exception=read('data/metadata/E994_inherited_SVG_whitespace_exception.json');assert exception['original_receipt_SHA256']==sha(source)
figure='papers/component_cipher_controls/v0.17/compatibility_counts.svg';prior='papers/component_cipher_controls/v0.16/compatibility_counts.svg';assert sha(figure)==sha(prior)==exception['exceptions'][figure]['SHA256']
assert subprocess.run(['git','show',':'+capture],cwd=R,capture_output=True,check=True).stdout==(R/capture).read_bytes()
p=subprocess.run(['git','diff','--cached','--check','--','.',':(exclude)'+capture],cwd=R,capture_output=True);folder=R/'logs/operational_lint/E994_completion_v1';folder.mkdir(exist_ok=False)
for name,value in [('stdout',p.stdout),('stderr',p.stderr)]:(folder/(name+'.bin')).open('xb').write(value)
assert p.returncode==0 and not p.stdout
write('data/metadata/E994_completion_lint_metadata.json',dict(utc=now(),status='PASS_ALL_OTHER_STAGED_TEXT',scoped_exception_only_unchanged_original_lint_capture=dict(path=capture,SHA256=sha(capture),originating_receipt=source,originating_receipt_SHA256=sha(source),originating_inherited_SVG_SHA256=sha(figure)),source_artifact_preserved_without_trimming=True,no_global_lint_or_gitattributes_change=True,default_lint_returncode_all_other_staged_paths=0,raw_source_lines_not_displayed=True,original_nonpass_and_premature_commit_retained=True))
print('E994 completion: default lint PASS for all other staged text; exact preserved inherited-SVG lint capture is the sole hash-bound exception.')
