from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1056_io as io
io.packages()
from tools.E1056_directory_A import inspect as A
from tools.E1056_directory_B_v2 import inspect as B
from tools.E1056_owned_PDFs_v2 import make
root=io.BASE+'/qualification/prep_v2';io.local(root).mkdir(parents=True,exist_ok=False);spec=io.read(io.SPEC);rows=[]
for name,keys,kind in [('absent',None,'leaf'),('empty',[],'leaf'),('ASCII',[b'(A)',b'(B)'],'leaf'),('nested',[b'(A)',b'(B)'],'nested'),('escaped',[b'(A\\(B\\))'],'leaf'),('UTF16ASCII',[b'<FEFF004100420043>'],'leaf'),('nonASCII',[b'<FEFF03B1>'],'leaf'),('control',[b'(A\\nB)'],'leaf'),('duplicate',[b'(A)',b'(A)'],'leaf'),('odd',[],'odd'),('ambiguous',[],'ambiguous'),('badnode',[],'badnode')]:
 path=root+'/'+name+'.pdf';io.local(path).open('xb').write(make(keys,kind));out=[]
 for fn in [A,B]:
  try:v=fn(io.local(path),spec);out.append(dict(status='COMPLETE',projection=v))
  except Exception as e:out.append(dict(status='REFUSED',error_class=type(e).__name__))
 rows.append(dict(case=name,actors=out,common_equal=all(v['status']=='COMPLETE'for v in out)and out[0]['projection']['common']==out[1]['projection']['common']))
io.write('data/metadata/E1056_owned_engine_probe_v2.json',dict(utc=io.now(),owned_only=True,source_PDF_parses=0,rows=rows))
print('E1056 owned engine behavior recorded; source not parsed.')
