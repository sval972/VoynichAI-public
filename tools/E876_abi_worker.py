from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];mode,out=sys.argv[1:];dest=(R/out).resolve();assert dest.is_relative_to(R/'results/E876/v1/qualification') and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode;prefix=dest.parent/(mode+'_abi_cache');assert not prefix.exists();prefix.mkdir();sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
import hashlib,ctypes.wintypes as w
from tools import E876_io as io
from tools.E876_null_reference import Native
api=Native();assert len(api.dll.CreateFileW.argtypes)==7 and len(api.dll.GetFileType.argtypes)==1 and len(api.dll.WriteFile.argtypes)==5 and len(api.dll.CloseHandle.argtypes)==1
file=Path(vars(w)['__file__']).resolve();io.write(out,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,declarations_loaded=True,device_query_open_type_write_close_functions_NOT_CALLED=True,wintypes_file=dict(path=file.as_posix(),bytes=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest()),no_target_imports=True));print('E876 ABI declarations only complete')
