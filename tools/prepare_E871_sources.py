from pathlib import Path
import sys,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
partial=read('data/metadata/E870_process_partial.json');assert partial['P0']=='PARTIAL_REQUIRED_RUNTIME_STAGE_PREIMPORT_GATE'
reg=read('data/metadata/E870_preregistration.json');docs=read('results/E870/v1/inventory_source_documents/manifest.json');profiles=[]
for p in reg['profiles']:
 matches=[d for d in docs['raw_documents'] if d['profile']==p['index'] and d['label']=='RECORD'];assert len(matches)==1;d=matches[0];assert sha(d['copy'])==d['SHA256']==p['RECORD_SHA256']
 profiles.append(dict(index=p['index'],name=p['name'],direct_site=p['direct_site'],allowed_payload_root=p['allowed_payload_root'],source=d['copy'],source_SHA256=d['SHA256']))
path='data/metadata/E871_source_history_lookup.json';s=subprocess.run([sys.executable,'-B','-X','utf8','tools/lookup_source_history.py','--sha256',sha('results/E870/v1/inventory_final.json'),'--output',path],cwd=R,capture_output=True,check=True)
write('data/metadata/E871_source_preparation.json',dict(utc=now(),before_registration_and_actual_path_classification=True,profiles=profiles,no_referenced_payload_reads=True,history=dict(path=path,SHA256=sha(path),summary=s.stdout.decode('utf8').strip()),manual_known_prior='E87031rawRECORDcopies/failureoutside exactsoftware root/partialpayloadreadextentUNKNOWN/no per-rowpartialledger. No firstuse/pristine/legitimacy claim.'))
print(json.dumps(dict(profiles=len(profiles),known_E870_partial_preserved=True)))
