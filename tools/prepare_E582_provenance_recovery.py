from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E582_preregistration.json')['bindings']);original=Path('tools/install_E582_local_z3.py').read_text(encoding='utf8');body=original[original.index('sys.path.insert(0,str(target));import z3'):];start=body.index('resolve_module=');end=body.index('limited=z3.Solver()',start)
replacement='''# Wrapper intentionally deletes its temporary _lib; resolve the actual native
# module containing the retained version-function pointer, not a basename guess.
function=z3.z3core.Z3_get_version.__defaults__[0].f
address=ctypes.cast(function,ctypes.c_void_p).value;assert address
get_handle=ctypes.windll.kernel32.GetModuleHandleExW;get_handle.argtypes=[wintypes.DWORD,ctypes.c_void_p,ctypes.POINTER(wintypes.HMODULE)];get_handle.restype=wintypes.BOOL
handle=wintypes.HMODULE();assert get_handle(0x00000004|0x00000002,ctypes.c_void_p(address),ctypes.byref(handle))
get_name=ctypes.windll.kernel32.GetModuleFileNameW;get_name.argtypes=[wintypes.HMODULE,wintypes.LPWSTR,wintypes.DWORD];get_name.restype=wintypes.DWORD
buffer=ctypes.create_unicode_buffer(32768);assert get_name(handle,buffer,32768)>0
native=Path(buffer.value).resolve();assert native.is_relative_to(target.resolve())
native_paths=[native.relative_to(root).as_posix()];dump(out/'loaded_native_paths.json',dict(paths=native_paths,OS_module_handle_paths=True,function_address_module_resolution=True,all_inside_project_target=True))
'''
body=body[:start]+replacement+body[end:]
header='''from pathlib import Path
import sys,platform,ctypes
from ctypes import wintypes
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E582_preregistration.json')['bindings'])
verify_bindings(load('data/metadata/E582_provenance_recovery_binding.json')['bindings'])
root=Path.cwd().resolve();target=root/'environments/E582_z3_5_1_0/site-packages';out=root/'results/E582/v1'
assert not (out/'controlled_smoke.json').exists() and not (out/'loaded_native_paths.json').exists()
'''
new=Path('tools/run_E582_provenance_recovery.py');assert not new.exists();new.write_text(header+body,encoding='utf8');copies=[]
for source,destination in [('tools/freeze_E582_dependency.py','tools/freeze_E582_dependency_after_recovery.py'),('tools/verify_E582_dependency.py','tools/verify_E582_dependency_after_recovery.py')]:
    text=Path(source).read_text(encoding='utf8');assert 'E582_LOCAL_PINNED_Z3_INSTALL_SMOKE' in text;text=text.replace('E582_LOCAL_PINNED_Z3_INSTALL_SMOKE','E582_LOCAL_PINNED_Z3_PROVENANCE_RECOVERY');dest=Path(destination);assert not dest.exists();dest.write_text(text,encoding='utf8');copies.append(dict(source=source,source_sha256=sha(source),new=destination,new_sha256=sha(dest),only_change='Require successful provenance-recovery guard, preserve failed initial guard'))
paths=['tools/prepare_E582_provenance_recovery.py',new.as_posix(),'tools/freeze_E582_dependency_after_recovery.py','tools/verify_E582_dependency_after_recovery.py','results/E582/v1/wheel_receipt.json','results/E582/v1/wheel_members.json','results/E582/v1/pip.stdout.txt','results/E582/v1/pip.stderr.txt','logs/storage_resume_2026_10_03/E582_LOCAL_PINNED_Z3_INSTALL_SMOKE.log','logs/storage_resume_2026_10_03/E582_LOCAL_PINNED_Z3_INSTALL_SMOKE_guard.json',load('results/E582/v1/wheel_receipt.json')['path']]
target=Path('data/metadata/E582_provenance_recovery_binding.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_recovery_smoke_or_audit=True,bindings={s:sha(s) for s in paths},cause='Installed wrapper deletes _lib after retaining function objects; temporary-global scan found no handles',correction='OS module resolution from retained native version-function address',no_reinstall_download_or_solver_constraint_change=True,transferred_controlled_test_bodies_unchanged=True,guard_only_audit_copies=copies,ordinary_sandbox_access_denied_resolved_by_authorized_read_only_elevation_not_disk_error=True))
