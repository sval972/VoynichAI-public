from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
source='tools/qualify_E858.py';s=(R/source).read_text(encoding='utf8');s=s[s.index('exceptions='):s.index('for label,member,content in')]
lines=[]
for line in s.splitlines():
 if line.startswith("files=defaults();files['open_clip/empty/']"):line=line[:line.index(";files=defaults();files.pop(DIST+'/LICENSE')")]
 if line.startswith("files=defaults();files.pop('open_clip/model.py')"):continue
 line=line.replace("b'X'*(2097152+1)","b'X'*(8388608+1)");lines.append(line)
header='''from pathlib import Path
from types import SimpleNamespace
import sys,io,zipfile,struct,zlib,random,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E867_io as io8,E867_archive_producer as ap,E867_archive_reference as aq
from tools.E858_fixtures import make,defaults,locations,DIST
OUT=io8.BASE+'/qualification/archive';io8.local(OUT).mkdir(parents=True);cases=[]
def parse(module,raw):
 rows,blobs,layout=module.archive(raw);records=module.record(blobs,DIST)
 return dict(member_count=len(rows),members=rows,RECORD=records,layout=layout)
p=SimpleNamespace(inspect=lambda raw:parse(ap,raw));q=SimpleNamespace(inspect=lambda raw:parse(aq,raw))
'''
tail='''
files=defaults();files['opaque_over_old_cap.bin']=random.Random(867).randbytes(3*1024**2)
large=make(files,compression=zipfile.ZIP_STORED);assert 2**21<len(large)<2**23
same('new_raw_and_compressed_caps_positive',large)
io8.write(io8.BASE+'/qualification_archive.json',dict(utc=io8.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,no_actual_source_ZIPparse=True,adapted_E858_archive_RECORD_cases=True,new_raw_compressed_cap_positive_above_old_2MiB=True))
print(json.dumps(dict(status='PASS',cases=len(cases))))
'''
dest='tools/qualify_E867_archive.py';(R/dest).open('xb').write((header+'\n'.join(lines)+tail).encode());write('data/metadata/E867_archive_qualification_adapter.json',dict(utc=now(),source=source,source_SHA256=sha(source),destination=dest,destination_SHA256=sha(dest),changes='archive/RECORD subset only; explicit DIST parameter wrappers; no old OpenCLIPmetadata/code/license cases; new8MiB rawcap negative and3MiB stored-positive'))
