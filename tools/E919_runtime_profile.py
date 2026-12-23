from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E919_io import write,PDFINFO,RENDERER,now
import pypdf,PIL, PIL.Image
paths={sys.executable,sys._base_executable,pypdf.__file__,PIL.__file__,PIL.Image.__file__,PDFINFO,RENDERER}
write('data/metadata/E919_selected_bundle_runtime.json',dict(utc=now(),runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(paths)],
 selected_runtime_files_only_not_full_environment=True))
