"""Read exact already pinned encoder runtime; never installs or changes it."""
from pathlib import Path
import ctypes
from ctypes import wintypes
from tools.run_positional_inventory import load,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.dictionary_dag_code_decision import _local_z3

def inspect_pinned_runtime():
    verify_bindings(load('results/E582/v1/installed_files.json'));z3=_local_z3();root=Path.cwd().resolve();target=root/'environments/E582_z3_5_1_0/site-packages';address=ctypes.cast(z3.z3core.Z3_get_version.__defaults__[0].f,ctypes.c_void_p).value;assert address;get_handle=ctypes.windll.kernel32.GetModuleHandleExW;get_handle.argtypes=[wintypes.DWORD,ctypes.c_void_p,ctypes.POINTER(wintypes.HMODULE)];get_handle.restype=wintypes.BOOL;handle=wintypes.HMODULE();assert get_handle(6,ctypes.c_void_p(address),ctypes.byref(handle));get_name=ctypes.windll.kernel32.GetModuleFileNameW;get_name.argtypes=[wintypes.HMODULE,wintypes.LPWSTR,wintypes.DWORD];get_name.restype=wintypes.DWORD;buffer=ctypes.create_unicode_buffer(32768);assert get_name(handle,buffer,32768)>0;native=Path(buffer.value).resolve();assert native.is_relative_to(target.resolve());return dict(version=z3.get_version_string(),module_path=Path(z3.__file__).relative_to(root).as_posix(),native_path=native.relative_to(root).as_posix(),native_sha256=sha(native),function_pointer_OS_module_resolution=True,all_installed_files_freshly_verified=True)
