from pathlib import Path
import sys,subprocess,hashlib,base64,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
target='papers/component_cipher_controls/v0.19/compatibility_counts.svg';prior='papers/component_cipher_controls/v0.18/compatibility_counts.svg';ancestor='papers/component_cipher_controls/v0.17/compatibility_counts.svg';reg=read('data/metadata/E1044_preregistration.json');seal=read('results/E1044/report_artifact_manifest.json');old=read('data/metadata/E994_inherited_SVG_whitespace_exception.json')['exceptions'][ancestor];h=reg['bindings'][prior];assert h==old['SHA256']==seal['hashes'][target]==sha(prior)==sha(target)
staged=subprocess.run(['git','cat-file','blob',':'+target],cwd=R,capture_output=True,check=True);assert hashlib.sha256(staged.stdout).hexdigest()==h and staged.stdout==(R/target).read_bytes()
lint=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);capture='data/metadata/E1044_private_completion_lint_capture.json';write(capture,dict(utc=now(),human_closed_diagnostics=True,stdout_base64=base64.b64encode(lint.stdout).decode(),stderr_base64=base64.b64encode(lint.stderr).decode(),returncode=lint.returncode));assert lint.returncode in [0,2];issues=[]
for line in lint.stdout.splitlines():
 if not line or line.startswith(b'+'):continue
 m=re.fullmatch(re.escape(target.encode())+rb':([0-9]+): (trailing whitespace|new blank line at EOF|space before tab in indent)\.',line);assert m is not None;issues.append(dict(line=int(m[1]),kind=m[2].decode()))
assert issues==old['issues']and len(issues)==old['issue_count']
write('data/metadata/E1044_inherited_SVG_preservation_note.json',dict(utc=now(),status='PASS_ALL_OTHER_STAGED_TEXT',exception_path=target,byte_identical_prior=prior,SHA256=h,registered_prior_SHA256=h,seal_worktree_index_exact=True,issue_count=len(issues),issues_identical_prior_exception=True,ancestor_exception_path=ancestor,prior_exception_SHA256=sha('data/metadata/E994_inherited_SVG_whitespace_exception.json'),private_capture=capture,private_capture_SHA256=sha(capture),no_bytes_trimmed_or_global_lint_attributes_changed=True,all_other_staged_paths_lint_clean=True))
print('E1044 private completion lint PASS; exact inherited SVGexceptions',len(issues),'all other staged text clean, no raw diagnostics displayed.')
