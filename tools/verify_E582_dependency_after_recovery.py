from pathlib import Path
import sys,zipfile,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E582_preregistration.json','data/metadata/E582_selected_wheel.json','data/metadata/E582_output_freeze.json']:verify_bindings(load(p)['bindings'])
for tag in ['E582_PINNED_PACKAGE_METADATA','E582_LOCAL_PINNED_Z3_PROVENANCE_RECOVERY']:check_guard(tag)
root=Path.cwd().resolve();out=Path('results/E582/v1');selected=load('data/metadata/E582_selected_wheel.json');receipt=load(out/'wheel_receipt.json');wheel=root/receipt['path'];assert sha(wheel)==selected['sha256']==receipt['sha256'] and wheel.stat().st_size==selected['size']==receipt['bytes'];smoke=load(out/'controlled_smoke.json');target=(root/smoke['target']).resolve();assert target.is_relative_to(root/'environments/E582_z3_5_1_0') and (root/smoke['module_path']).resolve().is_relative_to(target);installed=load(out/'installed_files.json');verify_bindings(installed);by_hash={}
for path,h in installed.items():assert (root/path).resolve().is_relative_to(target);by_hash.setdefault(h,[]).append(path)
rows=[];record_exception=[];members=load(out/'wheel_members.json')
with zipfile.ZipFile(wheel) as archive:
    assert len(members)==len([i for i in archive.infolist() if not i.is_dir()])
    for member in members:
        body=archive.read(member['name']);h=hashlib.sha256(body).hexdigest();assert h==member['sha256'] and len(body)==member['bytes']
        if member['name'].endswith('.dist-info/RECORD'):record_exception.append(member['name']);continue
        direct=target/member['name'];candidates=[direct.relative_to(root).as_posix()] if direct.is_file() and sha(direct)==h else [path for path in by_hash.get(h,[]) if Path(path).name==Path(member['name']).name];assert candidates,'Installed payload mismatch: '+member['name'];rows.append(dict(wheel_member=member['name'],installed=candidates,sha256=h))
assert len(record_exception)==1;assert smoke['status']=='PASS' and smoke['version'].startswith('5.1.0') and smoke['outcomes']==['sat','unsat','sat','unsat','unsat'];assert 1<=len(smoke['sat_value'])<=2 and set(smoke['sat_value'])<=set('01');assert smoke['resource_limited_status'] in ['sat','unsat','unknown'];native=load(out/'loaded_native_paths.json');assert native['paths'] and native['OS_module_handle_paths']
for path in native['paths']:assert (root/path).resolve().is_relative_to(target) and path in installed and path.lower().endswith('.dll')
dump(out/'independent_dependency_audit.json',dict(status='pass_project_local_pinned_dependency',P1=True,P2=True,P3=True,version=smoke['version'],wheel_sha256=selected['sha256'],verified_original_payload_files=len(rows),installer_rewritten_RECORD=record_exception,installed_files_rehashed=len(installed),loaded_native_paths=native['paths'],resource_limited_status=smoke['resource_limited_status'],controlled_values_logically_checked_without_z3_import=True,payload_matches=rows,no_corpus_or_inverse_model_use=True));print(dict(status='PASS',version=smoke['version'],payload_files=len(rows),installed_files=len(installed)))
