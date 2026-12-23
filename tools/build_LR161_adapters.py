from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
for p,h in read('data/metadata/LR161_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['LR160_io.py','LR160_request.py','LR160_entity.py','LR160_entity_worker.py','LR160_preflight.py','run_LR160.py','LR160_verify.py','run_LR160_final.py','prepare_LR160_reading.py'];manifest=[]
for name in names:
 source='tools/'+name;dest=source.replace('LR160','LR161');s=(R/source).read_text(encoding='utf8');changes=[('LR160','LR161'),('524288','2097152'),('bounded selected botanical item metadata research','bounded pinned OpenCLIP package metadata research')]
 if name=='LR160_verify.py':changes += [("'SELECTED_ITEM_METADATA_ONLY'","'PINNED_CANDIDATE_PACKAGE_METADATA'"),("'ORIGINAL_PDF_LOCATOR_ONLY_CONTENT_UNVERIFIED'","'EXACT_WHEEL_DESCRIPTOR_ONLY'"),("['selected_original_PDF']","['selected_wheel']"),("'NO_ELIGIBLE_ORIGINAL_PDF_DESCRIPTOR'","'NOT_READY'"),("'NO_FILES_IMAGES_MODEL_NATIVE'","'NO_PACKAGE_BYTES_INSTALL_MODEL_OR_NATIVE_ADMISSION'")]
 for a,b in changes:s=s.replace(a,b)
 extra=[]
 if name=='LR160_io.py':
  source2=(R/'tools/E856_io.py').read_text(encoding='utf8').split('\ndef assert_launch_permit():')[1];s+='\ndef assert_launch_permit():'+source2.replace('E856','LR161');extra.append('completedreleasegate permit check inheritedfromE856')
 if name=='run_LR160.py':
  old=" io.local(out).mkdir(exist_ok=False);";assert old in s;s=s.replace(old," if out==io.BASE+'/run' or raw==io.RAW:assert out==io.BASE+'/run' and raw==io.RAW;io.verify();io.assert_launch_permit()\n else:assert io.local(out).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(raw).is_relative_to(io.local(io.BASE+'/qualification'))\n"+old,1);extra.append('actualpipelinepermit beforemkdir; syntheticpathsconfined')
 if name=='LR160_request.py':
  old=" io.verify();assert type(index)is int";assert old in s;s=s.replace(old," io.verify();assert out==io.BASE+'/run' and raw==io.RAW;io.assert_launch_permit();permission=io.read('data/metadata/LR161_network_permission.json');assert permission['approved_exact_URL']==URLS[0] and permission['sandbox_permissions']=='require_escalated'\n assert type(index)is int",1);extra.append('networkworker refusesqualificationpaths andrequiresURLauthorization+permit')
 (R/dest).open('xb').write((s.rstrip()+'\n').encode());manifest.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),replacements=changes,prospective_changes=extra))
source='tools/issue_E856_launch_permit.py';dest='tools/issue_LR161_launch_permit.py';s=(R/source).read_text(encoding='utf8').replace('E856','LR161');(R/dest).open('xb').write(s.encode());manifest.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),replacements=[['E856','LR161']],prospective_changes=[]))
write('data/metadata/LR161_adapter_build_manifest.json',dict(utc=now(),before_actual_GET=True,adapters=manifest,unchanged_HTTP_entity_retention_dependencies=True,new_package_parser_separate=True));print(json.dumps(dict(adapters=len(manifest))))
