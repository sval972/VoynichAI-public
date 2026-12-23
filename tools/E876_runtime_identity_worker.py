from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];mode,out=sys.argv[1:];base=R/'results/operations/E876_runtime_identity_20261019';assert (R/out).resolve().is_relative_to(base) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode;prefix=base/(mode+'_cache');assert not prefix.exists();prefix.mkdir();sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
import ctypes,_ctypes,hashlib,json
from tools.E844_io import write,now
files=[Path(sys.executable).resolve()];nonfile=[]
for name,module in [('ctypes',ctypes),('_ctypes',_ctypes)]:
 filename=vars(module).get('__file__')
 if isinstance(filename,str):files.append(Path(filename).resolve())
 else:nonfile.append(dict(module=name,origin=vars(vars(module)['__spec__']).get('origin')))
assert os.name=='nt' and ctypes.sizeof(ctypes.c_wchar)==2
windows=Path(os.environ['SystemRoot']);files.extend([windows/'System32/kernel32.dll',windows/'System32/KernelBase.dll']);rows=[]
for path in files:
 assert path.is_file();raw=path.read_bytes();rows.append(dict(path=path.as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
write(out,dict(utc=now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,runtime_files=rows,nonfile_modules=nonfile,pointer_bytes=ctypes.sizeof(ctypes.c_void_p),WCHAR_bytes=ctypes.sizeof(ctypes.c_wchar),no_QueryDosDevice_CreateFile_GetFileType_WriteFile_calls=True,no_target_imports=True));print(json.dumps(dict(mode=mode,files=len(rows),device_probe=False)))
