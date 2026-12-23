from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E942_io as io
assert not io.local(io.RAW).exists()and not io.local(io.FREEZE).exists()
g=io.read('logs/storage_resume_2026_10_03/OP_E942_qualification_v2_guard.json');assert g['worker_returncode']==1
old='tools/E942_PDF_worker.py';archive='tools/E942_PDF_worker_PDFium_context_v2.py.bin';io.local(archive).open('xb').write(io.local(old).read_bytes())
text=io.local('tools/qualify_E942_v2.py').read_text('utf8').replace("q=io.BASE+'/qualification/v2';","q=io.BASE+'/qualification/v3';").replace("io.BASE+'/qualification_v2.json'","io.BASE+'/qualification_v3.json'");ast.parse(text);io.local('tools/qualify_E942_v3.py').open('x',encoding='utf8',newline='\n').write(text)
io.write('data/metadata/E942_pre_source_API_repair.json',dict(utc=io.now(),preserved_failed_worker=archive,preserved_failed_worker_SHA256=io.sha(archive),failed_qualification='OP_E942_qualification_v2',reason='Owned positive detected unsupported PdfPage/PdfTextPage context-manager API; explicit close finally implements same extractor',no_source_before_repair=True,no_predicate_or_fixture_change=True,new_qualification_subtree='results/E942/v1/qualification/v3',no_original_P0_partial=True))
print('E942 failed API edition preserved before explicit-close repair; fresh v3 harness created.')
