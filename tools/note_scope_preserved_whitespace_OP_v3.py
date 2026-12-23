"""Narrow, hash-bound raw PDF/text spacing exceptions; never display source lines."""
from pathlib import Path
import sys,subprocess,re,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
scope,tag=sys.argv[1:];assert re.fullmatch('E[0-9]+',scope)and re.fullmatch('[A-Za-z0-9_]{1,100}',tag)
root='results/'+scope+'/v1/';freeze='data/metadata/'+scope+'_code_freeze.json';bindings=dict(read(freeze)['bindings']);audit=root+'independent_audit.json'
if (R/audit).is_file():bindings.update(read(audit)['bindings'])
capture_bindings={};notice='data/metadata/'+scope+'_lint_capture_preservation_note.json'
if (R/notice).exists():
 note=read(notice)
 for path,h in note['originating_owned_source_hashes'].items():assert path in bindings and bindings[path]==h and sha(path)==h
 for path,h in note['retained_lint_capture_hashes'].items():
  assert path.startswith('logs/operational_lint/'+scope+'_')and path.endswith(('/stdout.bin','/stderr.bin'))and sha(path)==h
  capture_bindings[path]=h
 bindings.update(capture_bindings)
folder=R/'logs/operational_lint'/tag;folder.mkdir(parents=True,exist_ok=False);p=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True)
for name,value in [('stdout',p.stdout),('stderr',p.stderr)]:(folder/(name+'.bin')).open('xb').write(value)
assert p.returncode in [0,1,2];paths=set();issues=[]
for line in p.stdout.decode('utf8','strict').splitlines():
 m=re.fullmatch(r'(.+):(\d+): (trailing whitespace|new blank line at EOF|space before tab in indent)\.',line)
 if m:
  path,n,kind=m.group(1),int(m.group(2)),m.group(3);assert path in bindings and sha(path)==bindings[path]
  owned_pdf=path.startswith(root+'qualification/')and(path.endswith('.pdf')or bool(re.search(r'/source_[A-Za-z0-9_]+/entity[.]bin$',path)))
  extracted_text=path.startswith(root)and re.search(r'/[AB]/text/p[1-6]\.txt$',path)is not None
  retained_capture=path in capture_bindings
  assert owned_pdf or extracted_text or retained_capture,path
  if retained_capture:
   raw=(R/path).read_bytes();assert kind=='trailing whitespace'and re.fullmatch(rb'\++\d{10} \d{5} [nf] ',raw.split(b'\n')[n-1])
  if owned_pdf:
   raw=(R/path).read_bytes();assert raw.startswith(b'%PDF-')and re.fullmatch(rb'\d{10} \d{5} [nf] ',raw.split(b'\n')[n-1])
  paths.add(path);issues.append(dict(path=path,line=n,kind=kind,role='OWNED_PDF_XREF'if owned_pdf else'PRESERVED_OPERATIONAL_LINT_CAPTURE'if retained_capture else'PRESERVED_EXTRACTOR_RAW_TEXT'))
 else:assert line.startswith('+')or not line.strip(),'unexpected lint diagnostic retained undisplayed'
for path in paths:assert subprocess.run(['git','show',':'+path],cwd=R,capture_output=True,check=True).stdout==(R/path).read_bytes()
command=['git','diff','--cached','--check','--','.']+[':(exclude)'+path for path in sorted(paths)];rest=subprocess.run(command,cwd=R,capture_output=True);assert rest.returncode==0 and not rest.stdout
meta='data/metadata/'+scope+'_'+tag+'_whitespace_exception.json';write(meta,dict(utc=now(),script='tools/note_scope_preserved_whitespace_OP_v3.py',script_SHA256=sha('tools/note_scope_preserved_whitespace_OP_v3.py'),source_paths={path:sha(path)for path in sorted(paths)},issues=issues,raw_outputs={name:dict(path=(folder/(name+'.bin')).relative_to(R).as_posix(),bytes=len(value),sha256=hashlib.sha256(value).hexdigest())for name,value in [('stdout',p.stdout),('stderr',p.stderr)]},reason='Only hash-bound ownedPDF (including mock-acquisition entity copies) xref format spaces and retained unmodified extractor-text or explicitly hash-bound operational lint captures excluded; all other staged text passes default lint',source_bytes_and_gitattributes_unchanged=True,outside_original_immutable_code_freeze=True,raw_output_not_human_displayed=True))
print(json.dumps(dict(status='PASS_ALL_OTHER_STAGED_TEXT',exception_paths=len(paths),issue_count=len(issues),metadata=meta,raw_output_not_displayed=True)))
