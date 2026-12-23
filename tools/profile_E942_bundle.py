from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E942_io as io
import pypdf,pypdfium2,pypdfium2_raw,pypdfium2._helpers.textpage,pypdfium2_raw.bindings
paths={sys.executable,sys._base_executable,pypdf.__file__,pypdfium2.__file__,pypdfium2_raw.__file__,pypdfium2._helpers.textpage.__file__,pypdfium2_raw.bindings.__file__,io.PDFINFO}
dll=Path(pypdfium2_raw.__file__).parent/'pdfium.dll';assert dll.is_file();paths.add(str(dll))
io.write('data/metadata/E942_selected_bundle_runtime.json',dict(utc=io.now(),runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(paths)],selected_runtime_fingerprints_not_full_environment=True,no_source_or_PDF_processing=True))
print('E942 installed parser/PDFiumDLL/Poppler selectedruntime identities retained; no source.')
