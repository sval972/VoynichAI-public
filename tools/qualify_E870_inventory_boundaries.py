from pathlib import Path
import sys,os,json,copy
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E870_inventory_io as io,E870_inventory_producer as p,E870_inventory_reference as q
data=io.read(io.BASE+'/qualification/inventory/stage_good/inputs.json')['inputs'];profile=data['profiles'][0];target=Path(profile['direct_site'])/'pkg/a.py';original=os.lstat;cases=[]
class Stat:
 def __init__(self,value):self.value=value;self.st_file_attributes=getattr(value,'st_file_attributes',0)|1024
 def __getattr__(self,k):return getattr(self.value,k)
def fake(path,*a,**kw):
 result=original(path,*a,**kw);return Stat(result) if Path(path)==target else result
for fn in [p.record_path,q.record_path]:
 with patch('os.lstat',fake):
  try:fn(profile,'pkg/a.py')
  except ValueError:cases.append('injected_reparse_'+fn.__module__)
  else:raise AssertionError('reparse traversal')
folder=io.BASE+'/qualification/inventory/oversize_boundaries';io.local(folder).mkdir();site=io.local(folder);meta=site/'METADATA';meta.open('xb').write(b'x'*(2**21+1));d=copy.deepcopy(data);d['profiles'][0].update(direct_site=str(site),allowed_payload_root=str(site),METADATA_path=str(meta),RECORD_path=str(site/'RECORD'))
reader=Path.read_bytes
def guarded(path):
 if path==meta:raise AssertionError('oversize document was read')
 return reader(path)
for fn in [p.snapshot,q.snapshot]:
 with patch.object(Path,'read_bytes',guarded):
  try:fn(d)
  except ValueError:cases.append('oversize_not_read_'+fn.__module__)
  else:raise AssertionError('oversize')
io.write(io.BASE+'/qualification_inventory_boundaries.json',dict(utc=io.now(),status='PASS',source_free=True,cases=cases,reparse_injected_lstat_not_real_OS_link=True,oversize_document_not_read=True,no_actual_payload_inventory_or_imports=True));print(json.dumps(dict(status='PASS',cases=len(cases))))
