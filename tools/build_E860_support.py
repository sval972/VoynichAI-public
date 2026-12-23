from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,read,now
for p,h in read('data/metadata/E860_preregistration.json')['bindings'].items():assert sha(p)==h,p
rows=[]
for name in ['E859_io.py','E859_runtime_identity.py','E859_runtime_identity_worker.py','qualify_E859_release.py','E859_release_gate_contract.py','issue_E859_launch_permit.py','run_E859.py','run_E859_final.py']:
 source='tools/'+name;dest=source.replace('E859','E860');s=(R/source).read_text(encoding='utf8').replace('E859','E860');(R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),scope_label_only=True))
write('data/metadata/E860_support_build_manifest.json',dict(utc=now(),before_semantic_assets=True,adapters=rows,original_sources_unchanged=True));print(json.dumps(dict(adapters=len(rows))))
