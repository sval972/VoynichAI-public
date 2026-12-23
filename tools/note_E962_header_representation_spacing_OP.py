"""Only exact preserved stub-header terminal blank lines; no attribute changes."""
from pathlib import Path
import sys,subprocess,re,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
r=io.read('logs/operational_lint/E962_release_v1/receipt.json');bindings=io.read(io.FREEZE)['bindings'];raw=io.local(r['raw_outputs']['stdout']['path']).read_bytes();assert io.sha(r['raw_outputs']['stdout']['path'])==r['raw_outputs']['stdout']['sha256'];paths=set();issues=[]
for line in raw.decode('utf8').splitlines():
 m=re.fullmatch(r'(results/E962/v1/qualification/[^:]+/headers[.]bin):(\d+): new blank line at EOF[.]',line)
 if m:
  p,n=m.group(1),int(m.group(2));b=io.local(p).read_bytes();assert p in bindings and io.sha(p)==bindings[p]and b.endswith(b'\n\n')and b.splitlines()[-1]==b''and n==len(b.splitlines());assert subprocess.run(['git','show',':'+p],cwd=R,capture_output=True,check=True).stdout==b;paths.add(p);issues.append(dict(path=p,line=n,kind='PRESERVED_STUB_HEADER_REPRESENTATION_TERMINATOR'))
 else:assert line.startswith('+')or not line.strip()
assert len(issues)==r['issue_count'];rest=subprocess.run(['git','diff','--cached','--check','--','.']+[':(exclude)'+p for p in sorted(paths)],cwd=R,capture_output=True);assert rest.returncode==0 and not rest.stdout
io.write('data/metadata/E962_release_header_spacing_note.json',dict(utc=io.now(),source_paths={p:io.sha(p)for p in sorted(paths)},issues=issues,original_lint_receipt_SHA256=io.sha('logs/operational_lint/E962_release_v1/receipt.json'),all_other_staged_text_passed=True,raw_header_bytes_and_LFS_attributes_unchanged=True,only_owned_stub_header_representations_not_wire=True));print(json.dumps(dict(status='PASS_ALL_OTHER_STAGED_TEXT',preserved_header_paths=len(paths),issues=len(issues))))
