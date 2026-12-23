"""Exact frozen-byte exceptions; E1005 additionally preserves two validator EOFs."""
from pathlib import Path
import sys,re,subprocess,hashlib,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,local,sha,now
def run(scope,phase):
 assert re.fullmatch('E[0-9]+',scope)and phase in ['release','completion'];source='data/metadata/'+scope+'_code_freeze.json'if phase=='release'else'results/'+scope+'/report_artifact_manifest.json';v=read(source);bindings=v['bindings']if phase=='release'else v['hashes'];r=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);assert r.returncode in [0,1,2]and len(r.stdout)+len(r.stderr)<=2**20
 capture='logs/git_checks/'+scope+'_'+phase+'_preserved_bytes_lint_capture_v2.json';write(capture,dict(utc=now(),returncode=r.returncode,stdout_base64=base64.b64encode(r.stdout).decode(),stderr_base64=base64.b64encode(r.stderr).decode(),stdout_SHA256=hashlib.sha256(r.stdout).hexdigest(),stderr_SHA256=hashlib.sha256(r.stderr).hexdigest(),fresh_operational_capture=True))
 header=re.compile(r'(results/'+scope+r'/v1/(?:qualification/.+|raw/[0-9]+)/headers\.bin):[0-9]+: (new blank line at EOF\.|trailing whitespace\.)');eof={'tools/E1005_tree_frame_A.py','tools/E1005_tree_frame_B.py'}if scope=='E1005'else set();paths=set();kinds={};context=False
 for line in r.stdout.decode('utf8').splitlines():
  match=header.fullmatch(line);code=re.fullmatch(r'(tools/E1005_tree_frame_[AB]\.py):[0-9]+: new blank line at EOF\.',line)
  if match:paths.add(match.group(1));kinds[match.group(1)]='PRESERVED_HEADER';context=True
  elif code and code.group(1)in eof:paths.add(code.group(1));kinds[code.group(1)]='EXACT_FROZEN_COPIED_VALIDATOR_EOF';context=False
  elif line.startswith('+')and context:pass
  elif not line:pass
  else:raise ValueError('Unclassified staged lint diagnostic')
 if not paths:assert r.returncode==0
 checked={}
 for path in sorted(paths):
  raw=local(path).read_bytes();assert sha(path)==bindings[path];index=subprocess.run(['git','show',':'+path],cwd=R,capture_output=True,check=True).stdout;assert index==raw
  if path in eof:assert raw.endswith(b'\n\n')
  checked[path]=dict(SHA256=hashlib.sha256(index).hexdigest(),kind=kinds[path])
 clean=subprocess.run(['git','diff','--cached','--check','--','.']+[':(exclude)'+p for p in sorted(paths)],cwd=R,capture_output=True);assert clean.returncode==0
 note='data/metadata/'+scope+'_'+phase+'_preserved_bytes_lint_note_v2.json';write(note,dict(utc=now(),status='PASS_WITH_EXACT_FROZEN_OR_SEALED_BYTE_EXCEPTIONS',binding_source=source,binding_source_SHA256=sha(source),index_worktree_bound_byte_checks=checked,other_staged_lint_returncode=0,no_scientific_source_code_or_tracking_change=True,gitattributes_SHA256=sha('.gitattributes'),full_capture=capture));print('Exact preserved-byte lint exceptions verified; all other staged paths clean:',len(paths))
if __name__=='__main__':run(*sys.argv[1:])
