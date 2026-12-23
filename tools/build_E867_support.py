from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
for p,h in read('data/metadata/E867_preregistration.json')['bindings'].items():assert sha(p)==h,p
rows=[]
for name in ['E866_io.py','E866_release_gate_contract.py','issue_E866_launch_permit.py','run_E866_final.py','prepare_E866_reading.py','record_E866_reading.py']:
 source='tools/'+name;dest=source.replace('E866','E867');s=(R/source).read_text(encoding='utf8').replace('E866','E867');(R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),changes='scope labels only'))
for name in ['E858_contract.py','E858_reference.py']:
 source='tools/'+name;dest='tools/E867_archive_'+('producer' if name=='E858_contract.py' else 'reference')+'.py';s=(R/source).read_text(encoding='utf8');s=s[:s.index('\ndef metadata(')];s=s.replace("DIST='open_clip_torch-2.24.0.dist-info';CODE=", "UNUSED_CODE=")
 s=s.replace('def record(blobs):','def record(blobs,dist):').replace("DIST+'/RECORD'","dist+'/RECORD'")
 if name=='E858_contract.py':s=s.replace('len(raw)>2097152','len(raw)>8388608').replace('f.compress_size>2097152','f.compress_size>8388608')
 else:s=s.replace('len(raw)>2**21','len(raw)>2**23').replace('packed>2**21','packed>2**23')
 (R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),changes='archive/RECORD prefix only; explicit dist parameter, raw/compressed cap8MiB; no metadata or code-path logic'))
write('data/metadata/E867_support_build_manifest.json',dict(utc=now(),before_actual_ZIPparse=True,adapters=rows,original_sources_unchanged=True));print(json.dumps(dict(adapters=len(rows))))
