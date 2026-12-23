from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,read,now
for p,h in read('data/metadata/E859_preregistration.json')['bindings'].items():assert sha(p)==h,p
rows=[]
for name in ['E858_io.py','E858_runtime_identity.py','E858_runtime_identity_worker.py','qualify_E858_release.py','E858_release_gate_contract.py','issue_E858_launch_permit.py','run_E858.py','run_E858_final.py']:
 source='tools/'+name;dest=source.replace('E858','E859');s=(R/source).read_text(encoding='utf8').replace('E858','E859').replace('network_AST_code_review_extraction_install_model_native','package_execution_install_network_weights_model_native');(R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),scope_label_and_boundary_field_only=True))
write('data/metadata/E859_support_build_manifest.json',dict(utc=now(),before_actual_module_body_parse=True,adapters=rows,original_sources_unchanged=True));print(json.dumps(dict(adapters=len(rows))))
