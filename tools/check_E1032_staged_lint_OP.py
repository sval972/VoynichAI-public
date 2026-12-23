"""Private Git lint, with exact frozen/sealed header-byte exceptions only."""
from pathlib import Path
import sys,re,subprocess,hashlib,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
phase=sys.argv[1];assert phase in ['release','completion']
manifest='data/metadata/E1032_code_freeze.json' if phase=='release' else 'results/E1032/report_artifact_manifest.json'
m=read(manifest);bindings=m['bindings'] if phase=='release' else m['hashes'];allowed={}
for p,h in bindings.items():
 if re.fullmatch(r'results/E1032/v1/(?:qualification/.+|raw)/(?:headers|partial_headers|retained_entity)\.bin',p):
  assert sha(p)==h
  b=subprocess.run(['git','cat-file','blob',':'+p],cwd=R,capture_output=True,check=True).stdout
  assert hashlib.sha256(b).hexdigest()==h and b==(R/p).read_bytes();allowed[p]=h
v=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True)
stem='data/metadata/E1032_'+phase+'_private_lint'
write(stem+'_capture.json',dict(utc=now(),human_closed_diagnostics=True,stdout_base64=base64.b64encode(v.stdout).decode(),stderr_base64=base64.b64encode(v.stderr).decode(),returncode=v.returncode))
assert v.returncode in [0,2];issues=[]
for line in v.stdout.splitlines():
 if not line or line.startswith(b'+'):continue
 hit=re.fullmatch(rb'(.+):([0-9]+): (trailing whitespace|new blank line at EOF|space before tab in indent)\.',line);assert hit is not None
 p=hit[1].decode('utf8');assert p in allowed
 issues.append(dict(path=p,line=int(hit[2]),kind=hit[3].decode()))
write(stem+'_note.json',dict(utc=now(),status='PASS',phase=phase,exact_frozen_or_sealed_worktree_index_captures=allowed,exceptions=issues,all_other_staged_text_clean=True,no_source_bytes_trimmed=True,no_global_attribute_change=True,manifest_SHA256=sha(manifest),private_capture_SHA256=sha(stem+'_capture.json')))
print('E1032',phase,'private lint PASS; exact preserved-capture exceptions',len(issues),'no raw diagnostics displayed.')
