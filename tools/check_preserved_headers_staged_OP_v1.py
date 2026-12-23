"""Classify only exact frozen/sealed raw header lint exceptions, without repair."""
from pathlib import Path
import sys,re,subprocess,hashlib,base64,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,local,sha,now
def run(scope,phase):
 if re.fullmatch('E[0-9]+',scope)is None or phase not in ['release','completion']:raise ValueError('scope/phase')
 source='data/metadata/'+scope+'_code_freeze.json'if phase=='release'else'results/'+scope+'/report_artifact_manifest.json';v=read(source);bindings=v['bindings']if phase=='release'else v['hashes'];r=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);assert r.returncode in [0,1,2]and len(r.stdout)+len(r.stderr)<=2**20
 capture='logs/git_checks/'+scope+'_'+phase+'_header_lint_capture_v1.json';write(capture,dict(utc=now(),returncode=r.returncode,stdout_base64=base64.b64encode(r.stdout).decode(),stderr_base64=base64.b64encode(r.stderr).decode(),stdout_SHA256=hashlib.sha256(r.stdout).hexdigest(),stderr_SHA256=hashlib.sha256(r.stderr).hexdigest(),fresh_operational_capture_not_source_reading=True))
 pattern=re.compile(r'(results/'+scope+r'/v1/(?:qualification/.+|raw/[0-9]+)/headers\.bin):[0-9]+: (new blank line at EOF\.|trailing whitespace\.)');paths=set();context=False
 for line in r.stdout.decode('utf8').splitlines():
  match=pattern.fullmatch(line)
  if match:paths.add(match.group(1));context=True
  elif line.startswith('+')and context:pass
  elif not line:pass
  else:raise ValueError('Non-header staged lint diagnostic; preserve bytes and inspect separately')
 if not paths:assert r.returncode==0
 checked={}
 for path in sorted(paths):
  raw=local(path).read_bytes();assert sha(path)==bindings[path];index=subprocess.run(['git','show',':'+path],cwd=R,capture_output=True,check=True).stdout;assert index==raw;checked[path]=hashlib.sha256(index).hexdigest()
 args=['git','diff','--cached','--check','--','.']+[':(exclude)'+p for p in sorted(paths)];clean=subprocess.run(args,cwd=R,capture_output=True);assert clean.returncode==0
 note='data/metadata/'+scope+'_'+phase+'_preserved_header_lint_note.json';write(note,dict(utc=now(),status='PASS_WITH_EXACT_FROZEN_OR_SEALED_HEADER_EXCEPTIONS',binding_source=source,binding_source_SHA256=sha(source),index_worktree_bound_byte_checks=checked,non_header_staged_lint_returncode=0,raw_source_and_tracking_unchanged=True,gitattributes_SHA256=sha('.gitattributes'),full_fresh_capture=capture));print(json.dumps(dict(scope=scope,phase=phase,checked_raw_header_exceptions=len(paths),other_staged_lint='PASS',no_source_byte_or_tracking_change=True)))
if __name__=='__main__':run(*sys.argv[1:])
