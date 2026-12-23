from pathlib import Path
import sys,hashlib,json,datetime,array,struct,_struct,gzip,zlib
from tools.E981_runtime import identify
def snapshot():
 paths={str(Path(sys.executable).resolve())};descriptors=[]
 for module in [json,hashlib,datetime,array,struct,_struct,gzip,zlib]:
  d=dict(name=module.__name__,origin=getattr(getattr(module,'__spec__',None),'origin',None),file=getattr(module,'__file__',None),builtin_member=module.__name__ in sys.builtin_module_names);descriptors.append(dict(**d,classification=identify(d)))
  if d['file']:paths.add(str(Path(d['file']).resolve()))
 for name in [f'python{sys.version_info.major}{sys.version_info.minor}.dll','python3.dll']:
  p=Path(sys.base_prefix)/name
  if p.is_file():paths.add(str(p.resolve()))
 return dict(selected_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(paths)],module_descriptors=descriptors,unsigned_short_itemsize=array.array('H').itemsize,byteorder=sys.byteorder,zlib_compile_version=zlib.ZLIB_VERSION,zlib_runtime_version=zlib.ZLIB_RUNTIME_VERSION,not_full_environment_or_module_execution_trace=True,shared_gzip_zlib_JSON_hash_runtime_not_independent_source=True)
def qualify():
 from tools.E981_runtime import qualify as Q
 Q();assert array.array('H').itemsize==2 and array.array('I').itemsize==4;return dict(status='PASS',selected_runtime_snapshot=snapshot(),fixed_little_endian_universal_math_storage_preserved=True)
