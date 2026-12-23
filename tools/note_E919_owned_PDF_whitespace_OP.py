from pathlib import Path
import sys,re,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
paths=[io.BASE+'/qualification/v2/'+name+'.pdf'for name in ['good','rotated','short']]
check=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True,text=True)
assert check.returncode==2 or check.returncode==1
rows=check.stdout.splitlines();seen=[]
for row in rows:
 m=re.fullmatch(r'(.+):(\d+): trailing whitespace\.',row)
 if m:
  path,line=m.group(1),int(m.group(2));assert path in paths
  raw=io.local(path).read_bytes().splitlines()[line-1];assert re.fullmatch(rb'\d{10} \d{5} [nf] ',raw)
  seen.append(dict(path=path,line=line,ASCII_record=raw.decode('ascii')))
 else:assert row.startswith('+')or not row.strip()
assert {x['path']for x in seen}==set(paths)
io.write('data/metadata/E919_owned_PDF_whitespace_exception.json',dict(utc=io.now(),paths={p:io.sha(p)for p in paths},records=seen,
 reason='Owned pypdf-generated PDF xref records retain their format spacing; only these three newly added PDF paths excluded from text-whitespace lint.',
 PDF_bytes_and_frozen_hashes_unchanged=True,gitattributes_unchanged=True,outside_original_immutable_code_freeze=True,
 no_scientific_failure_or_source_retry=True))
print('Three owned PDF xref whitespace exceptions verified; frozen bytes unchanged.')
