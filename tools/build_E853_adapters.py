from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
reg=read('data/metadata/E853_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
names=['E852_io.py','E852_contract.py','E852_reference.py','E852_png_worker.py','run_E852.py','E852_verify.py','E852_reading.py','record_E852_observation.py','E852_view_intent.py','run_E852_final.py']
manifest=[]
for name in names:
 source='tools/'+name;dest=source.replace('E852','E853');s=(R/source).read_text(encoding='utf8');changes=[('E852','E853')]
 if name in ['E852_contract.py','E852_reference.py']:s=s.split('\ndef inventory(')[0]+'\n'
 changes += [('range(1,9)','range(9,17)'),('[1,2,3,4,5,6,7,8]','[9,10,11,12,13,14,15,16]')]
 if name=='run_E852.py':changes += [("'-f','1','-l','8'","'-f','9','-l','16'")]
 if name=='E852_verify.py':changes += [("'-f','1','-l','8'","'-f','9','-l','16'")]
 if name=='E852_view_intent.py':changes += [('range(1,n)','range(9,n)'),('range(n,9)','range(n,17)'),("w['pages'][n-1]","w['pages'][n-9]")]
 counts=[]
 for old,new in changes:
  count=s.count(old);s=s.replace(old,new);counts.append(dict(old=old,new=new,occurrences=count))
 assert not (R/dest).exists();(R/dest).write_bytes(s.encode());manifest.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),replacements=counts,unused_E852_bibliographic_inventory_removed=name in ['E852_contract.py','E852_reference.py']))
write('data/metadata/E853_adapter_build_manifest.json',dict(utc=now(),before_new_source_render_or_views=True,adapters=manifest,baseline='immutable qualifiedE852 render/geometry/PNG/viewrecord architecture',new_pairs_logic_separate=True));print(json.dumps(dict(adapters=len(manifest))))
