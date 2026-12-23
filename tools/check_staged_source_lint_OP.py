"""Capture lint privately; preserve one explicitly sealed raw source verbatim."""
from pathlib import Path
import sys,subprocess,hashlib,base64,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
scope=sys.argv[1];version=sys.argv[2];assert re.fullmatch(r'E[0-9]+',scope) and re.fullmatch(r'v[0-9]+',version)
source='results/'+scope+'/v1/source_reading/whole_source_utf8.txt';manifest='results/'+scope+'/report_artifact_manifest.json';seal=read(manifest);expected=seal['hashes'].get(source)
if expected is not None:
 assert sha(source)==expected
 indexed=subprocess.run(['git','cat-file','blob',':'+source],cwd=R,capture_output=True,check=True);assert hashlib.sha256(indexed.stdout).hexdigest()==expected
lint=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True)
stem='data/metadata/OP_'+scope+'_completion_lint_'+version;write(stem+'_capture.json',dict(utc=now(),human_closed_source_diagnostics=True,stdout_base64=base64.b64encode(lint.stdout).decode(),stderr_base64=base64.b64encode(lint.stderr).decode(),returncode=lint.returncode))
assert lint.returncode in [0,2];lines=lint.stdout.splitlines();assert len(lines)%2==0;exceptions=[]
for i in range(0,len(lines),2):
 m=re.fullmatch(re.escape(source.encode())+rb':([0-9]+): trailing whitespace\.',lines[i]);assert m is not None and expected is not None
 number=int(m[1]);raw_lines=(R/source).read_bytes().splitlines();assert 1<=number<=len(raw_lines) and lines[i+1]==b'+'+raw_lines[number-1];exceptions.append(number)
write(stem+'_note.json',dict(utc=now(),status='PASS',source=source,sealed_worktree_index_SHA256=expected,exception_lines=exceptions,exception_kind='EXACT_SEALED_RAW_SOURCE_TRAILING_WHITESPACE_ONLY',raw_source_not_trimmed=True,all_other_staged_paths_clean=True,private_capture_SHA256=sha(stem+'_capture.json'),checker_SHA256=sha('tools/check_staged_source_lint_OP.py'),manifest_SHA256=sha(manifest)))
print(scope,'private staged lint PASS; narrow exact source exceptions',len(exceptions),'no raw diagnostics displayed.')
