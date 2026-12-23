from pathlib import Path
import sys,math,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write
files={Path(sys.executable).resolve()};file=getattr(math,'__file__',None);origin=math.__spec__.origin
if file is not None:files.add(Path(file).resolve())
else:assert origin in ['built-in','frozen']
write(sys.argv[1],dict(interpreter=Path(sys.executable).resolve().as_posix(),math_origin=origin,math_file=None if file is None else Path(file).resolve().as_posix(),math_builtin_backing_in_interpreter=file is None,runtime_files=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(files)],math_erf_zero=math.erf(0),no_target_package_import=True));print('Selected numeric standard-library runtime identity recorded')
