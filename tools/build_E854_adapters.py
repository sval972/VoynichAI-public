from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
reg=read('data/metadata/E854_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
names=['E853_io.py','E853_contract.py','E853_reference.py','E853_png_worker.py','run_E853.py','E853_verify.py','E853_reading.py','record_E853_observation.py','E853_view_intent.py','run_E853_final.py'];manifest=[]
for name in names:
 source='tools/'+name;dest=source.replace('E853','E854');s=(R/source).read_text(encoding='utf8');changes=[('E853','E854'),('range(9,17)','range(17,33)'),('[9,10,11,12,13,14,15,16]','list(range(17,33))'),('40*1024**2','64*1024**2'),('41943040','67108864'),('25165824','33554432')]
 if name in ['run_E853.py','E853_verify.py']:changes += [("'-f','9','-l','16'","'-f','17','-l','32'")]
 if name=='E853_verify.py':changes += [('len(rows)==8','len(rows)==16')]
 if name=='E853_view_intent.py':changes += [('range(9,n)','range(17,n)'),('range(n,17)','range(n,33)'),("w['pages'][n-9]","w['pages'][n-17]")]
 counts=[]
 for old,new in changes:
  n=s.count(old);s=s.replace(old,new);counts.append(dict(old=old,new=new,occurrences=n))
 s=s.rstrip()+'\n';assert not (R/dest).exists();(R/dest).write_bytes(s.encode());manifest.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),replacements=counts,prospective_EOF_blank_line_cleanup=True))
write('data/metadata/E854_adapter_build_manifest.json',dict(utc=now(),before_new_source_render_or_views=True,adapters=manifest,baseline='immutableE853 qualified architecture; E853results andbytes unchanged',primary_inherited_logic_separate=True));print(json.dumps(dict(adapters=len(manifest))))
