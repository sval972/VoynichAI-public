"""New bundled-context SOFTWARE import probe; no PDF creation or document APIs."""
from pathlib import Path
import sys
import json
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools.E896_common import read

spec = read('data/metadata/E1103_input_spec.json')
assert sys.executable.replace('\\', '/').casefold() == spec['bundled'].casefold()
vendor = R / spec['vendor_target']
assert vendor.is_relative_to(R) and 'E1056_pdf2' not in str(vendor)
sys.path.insert(0, str(vendor))
import pymupdf
import pypdf
import reportlab

actual = Path(pymupdf.__file__).resolve()
assert actual.is_relative_to(vendor.resolve())
assert pymupdf.VersionBind == '1.26.3'
assert pypdf.__version__ == '6.10.0' and reportlab.Version == '4.4.9'
print(json.dumps(dict(status='SOFTWARE_IMPORT_PROBE_ONLY',
    interpreter=sys.executable, version=sys.version,
    modules={name: dict(path=module.__file__, version=version) for name, module, version in [
        ('pymupdf', pymupdf, pymupdf.VersionBind),
        ('pypdf', pypdf, pypdf.__version__), ('reportlab', reportlab, reportlab.Version)]},
    document_API_calls=0, PDF_authoring_calls=0, REAL_SOURCE_accesses=0,
    not_a_reader_runtime_or_extraction_qualification=True), ensure_ascii=True))
