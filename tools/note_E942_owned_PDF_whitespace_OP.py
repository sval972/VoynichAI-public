from pathlib import Path
import sys,re,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E942_io as io
check=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True,text=True);assert check.returncode in [1,2];rows=check.stdout.splitlines();seen=[];paths=set();f=io.read(io.FREEZE)
for line in rows:
 m=re.fullmatch(r'(.+):(\d+): trailing whitespace\.',line)
 if m:
  p,n=m.group(1),int(m.group(2));assert p.startswith(io.BASE+'/qualification/')and p in f['bindings']and io.sha(p)==f['bindings'][p]and io.local(p).read_bytes().startswith(b'%PDF-')
  raw=io.local(p).read_bytes().splitlines()[n-1];assert re.fullmatch(rb'\d{10} \d{5} [nf] ',raw);seen.append(dict(path=p,line=n,ASCII_record=raw.decode('ascii')));paths.add(p)
 else:assert line.startswith('+')or not line.strip(),line
assert len(paths)==15 and len(seen)==105
for p in paths:assert subprocess.run(['git','show',':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
command=['git','diff','--cached','--check','--','.']+[':(exclude)'+p for p in sorted(paths)];remaining=subprocess.run(command,cwd=R,capture_output=True,text=True);assert remaining.returncode==0 and not remaining.stdout
io.write('data/metadata/E942_owned_PDF_whitespace_exception.json',dict(utc=io.now(),script_SHA256=io.sha('tools/note_E942_owned_PDF_whitespace_OP.py'),paths={p:io.sha(p)for p in sorted(paths)},records=seen,reason='Only15exact owned syntheticPDF fixture/capture paths and105 format-requiredxref record spaces; all other staged content passes default text whitespace check',PDF_bytes_and_frozen_hashes_unchanged=True,gitattributes_unchanged=True,outside_original_immutable_code_freeze=True,all_other_staged_text_checked=True,no_source_or_scientific_rerun=True))
print('E942 exactly15 ownedPDF/105xref whitespace records checked; every other staged path passes.')
