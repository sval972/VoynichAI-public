from pathlib import Path
import sys,platform,ctypes
from ctypes import wintypes
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E582_preregistration.json')['bindings'])
verify_bindings(load('data/metadata/E582_provenance_recovery_binding.json')['bindings'])
root=Path.cwd().resolve();target=root/'environments/E582_z3_5_1_0/site-packages';out=root/'results/E582/v1'
assert not (out/'controlled_smoke.json').exists() and not (out/'loaded_native_paths.json').exists()
sys.path.insert(0,str(target));import z3
assert Path(z3.__file__).resolve().is_relative_to(target) and z3.get_version_string().startswith('5.1.0');alphabet=z3.Plus(z3.Union(z3.Re('0'),z3.Re('1')));x=z3.String('E582_x');y=z3.String('E582_y');solver=z3.Solver();solver.set(timeout=1000,rlimit=1000000);solver.add(z3.InRe(x,alphabet),z3.Length(x)<=2);status1=str(solver.check());value=solver.model().eval(x,model_completion=True).as_string();assert status1=='sat' and 1<=len(value)<=2 and set(value)<=set('01');solver.push();solver.add(x=='0',x=='1');status2=str(solver.check());assert status2=='unsat';solver.pop();status3=str(solver.check());assert status3=='sat';solver.push();solver.add(x=='2');status4=str(solver.check());assert status4=='unsat';solver.pop();solver.push();solver.add(z3.Distinct(x,y),x=='0',y=='0');status5=str(solver.check());assert status5=='unsat';solver.pop()
# Wrapper intentionally deletes its temporary _lib; resolve the actual native
# module containing the retained version-function pointer, not a basename guess.
function=z3.z3core.Z3_get_version.__defaults__[0].f
address=ctypes.cast(function,ctypes.c_void_p).value;assert address
get_handle=ctypes.windll.kernel32.GetModuleHandleExW;get_handle.argtypes=[wintypes.DWORD,ctypes.c_void_p,ctypes.POINTER(wintypes.HMODULE)];get_handle.restype=wintypes.BOOL
handle=wintypes.HMODULE();assert get_handle(0x00000004|0x00000002,ctypes.c_void_p(address),ctypes.byref(handle))
get_name=ctypes.windll.kernel32.GetModuleFileNameW;get_name.argtypes=[wintypes.HMODULE,wintypes.LPWSTR,wintypes.DWORD];get_name.restype=wintypes.DWORD
buffer=ctypes.create_unicode_buffer(32768);assert get_name(handle,buffer,32768)>0
native=Path(buffer.value).resolve();assert native.is_relative_to(target.resolve())
native_paths=[native.relative_to(root).as_posix()];dump(out/'loaded_native_paths.json',dict(paths=native_paths,OS_module_handle_paths=True,function_address_module_resolution=True,all_inside_project_target=True))
limited=z3.Solver();limited.set(timeout=1000,rlimit=1);limited.add(z3.InRe(x,alphabet),z3.InRe(y,alphabet),z3.Length(x)>=1,z3.Length(y)>=1,x!=y);limited_status=str(limited.check());limited_reason=limited.reason_unknown() if limited_status=='unknown' else None
inventory={s.relative_to(root).as_posix():sha(s) for s in target.rglob('*') if s.is_file()};dump(out/'installed_files.json',inventory);dump(out/'controlled_smoke.json',dict(status='PASS',version=z3.get_version_string(),version_tuple=z3.get_version(),module_path=Path(z3.__file__).relative_to(root).as_posix(),target=target.relative_to(root).as_posix(),python=sys.executable,platform=platform.machine(),sat_value=value,outcomes=[status1,status2,status3,status4,status5],resource_limited_status=limited_status,resource_limited_reason=limited_reason,solver_path_is_dependency_only=True,no_corpus_or_inverse_model_use=True));print(dict(status='PASS',version=z3.get_version_string(),files=len(inventory),resource_limited_status=limited_status))
