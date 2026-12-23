from pathlib import Path
import sys,logging,io,hashlib
sys.path.insert(0,str(Path.cwd()))
from pypdf import PdfReader
from tools.run_positional_inventory import load,dump,sha
R=Path('literature/raw/LR027');source=R/'Davis_2020_original_article_v1.pdf';receipt=load(R/'download_attempt2.json');assert sha(source)==receipt['sha256'];out=R/'text_extraction_validation_v1.json';warning_path=R/'parser_diagnostics_v1.txt';assert not out.exists() and not warning_path.exists()
capture=io.StringIO();handler=logging.StreamHandler(capture);logger=logging.getLogger('pypdf');logger.addHandler(handler)
try:
 reader=PdfReader(source);actual=[dict(PDF_page=i+1,text=page.extract_text()) for i,page in enumerate(reader.pages)]
finally:logger.removeHandler(handler)
assert actual==load(R/'text_pages_v1.json');warning_path.write_text(capture.getvalue(),encoding='utf-8');md5=hashlib.md5(source.read_bytes()).hexdigest();etag=receipt['headers']['ETag'].strip('"')
dump(out,dict(status='pass',same_library_readonly_extraction_roundtrip=True,no_independent_software_claim=True,source_sha256=sha(source),source_bytes=source.stat().st_size,server_ETag=etag,md5=md5,server_ETag_equals_md5=etag==md5,text_sha256=sha(R/'text_pages_v1.json'),pages=21,diagnostic_path=warning_path.as_posix(),diagnostic_sha256=sha(warning_path),physical_disk_failure=False,no_figures_rendered=True));print(dict(status='pass',pages=21,server_ETag_equals_md5=etag==md5,diagnostics_preserved=True))
