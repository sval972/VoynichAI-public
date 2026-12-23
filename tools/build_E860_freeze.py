from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
src='tools/freeze_E858.py';dest='tools/freeze_E860.py';s=(R/src).read_text(encoding='utf8').replace('E858','E860').replace('E860_OPENCLIP_WHEEL_INTEGRITY_METADATA_PROTOCOL','E860_FIXED_OPENCLIP_ASSET_READINESS_PROTOCOL').replace("q['no_actual_source_wheel_parse']","q['no_actual_source_asset_parse']").replace('before_actual_source_ZIP_parse=True','before_actual_source_semantic_asset_parse=True')
s=s.replace("tags=['E860_registration_v1','OP_E860_build_v1','E860_qualification_v1','E860_release_qualification_v1']","tags=['E860_registration_v1','OP_E860_build_v1','OP_E860_final_support_build_v1','E860_qualification_v1','E860_release_qualification_v1']")
s=s.replace("paths=sorted(set(paths))","paths+=['tools/E858_reference.py','tools/E858_contract.py','tools/E858_fixtures.py'];paths=sorted(set(paths))")
s=s.replace("q=io.read(io.BASE", "for x in io.read('data/metadata/E860_final_support_build_manifest.json')['adapters']:assert io.sha(x['source'])==x['source_sha256'] and io.sha(x['destination'])==x['destination_sha256']\nq=io.read(io.BASE",1)
(R/dest).open('xb').write(s.encode());write('data/metadata/E860_freeze_build_manifest.json',dict(utc=now(),source=src,source_SHA256=sha(src),destination=dest,destination_SHA256=sha(dest),changes=['scope/protocol and asset boundary labels','both adapter manifests verified','source-free archive dependencies explicit','additional completed build guard'],no_actual_asset_parse=True));print('Prospective E860 freeze builder created')
