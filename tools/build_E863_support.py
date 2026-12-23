from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
for p,h in read('data/metadata/E863_preregistration.json')['bindings'].items():assert sha(p)==h,p
rows=[]
for name in ['E862_io.py','E862_release_gate_contract.py','issue_E862_launch_permit.py','run_E862_final.py','prepare_E862_reading.py','record_E862_reading.py','audit_E862.py']:
 source='tools/'+name;dest=source.replace('E862','E863');s=(R/source).read_text(encoding='utf8').replace('E862','E863')
 if name=='E862_io.py':s+='\n_original_verify=verify\ndef verify():\n _original_verify()\n from tools.E863_tooling import verify as tooling_verify\n tooling_verify()\n'
 if name=='audit_E862.py':s=s.replace('no_alternative_filename_listing_compatibility_selection_request_package_model_or_native=True','no_request_package_bytes_install_model_or_native=True')
 (R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),changes='scope labels; io adds current-tooling hash verification; audit admits newly registered descriptor eligibility, no package/model use'))
write('data/metadata/E863_support_build_manifest.json',dict(utc=now(),before_actual_candidates=True,adapters=rows,original_sources_unchanged=True));print(json.dumps(dict(adapters=len(rows))))
