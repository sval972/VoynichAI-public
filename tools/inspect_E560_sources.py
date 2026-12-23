from pathlib import Path
from datetime import datetime,timezone
import sys,unittest,io,logging,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.imaging.bounded_classic_tiff_directory import inspect_prefix
from pypdf import PdfReader
p=load('data/metadata/E560_preregistration.json');verify_bindings(p['bindings']);check_guard('E560_THREE_BOUNDED_SOURCE_REQUESTS');suite=unittest.defaultTestLoader.discover('tests',pattern='test_bounded_classic_tiff_directory.py');test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful() and test.testsRun==12;rows=[];doc=[];warnings=io.StringIO();handler=logging.StreamHandler(warnings);logger=logging.getLogger('pypdf');logger.addHandler(handler)
try:
    for q,r in zip(p['requests'],load('results/E560/request_summary.json')['requests']):
        item=dict(identity=q['identity'],status='NO_ADMITTED_METADATA',source_request_status=r['status'])
        if r['status']=='SAVED_BOUNDED_SOURCE_BYTES_NOT_CONTENT_ADMITTED':
            data=Path(r['raw_path']).read_bytes();assert sha(r['raw_path'])==r['sha256'] and len(data)<=q['cap']
            if q['identity']=='README':
                declared=r['response_headers'].get('Content-Length');complete=r['HTTP_status']==200 and data.startswith(b'%PDF-') and b'%%EOF' in data[-1024:] and (declared is None or int(declared)==len(data))
                if complete:
                    reader=PdfReader(io.BytesIO(data));assert len(reader.pages)<=10;doc=[dict(PDF_page=i+1,text=page.extract_text()) for i,page in enumerate(reader.pages)];assert sum(len(x['text']) for x in doc)<=50000;item.update(status='COMPLETE_SMALL_INSTRUCTIONS_PDF_TEXT_ONLY',PDF_pages=len(doc))
                else:item.update(status='REFUSED_NOT_COMPLETE_SMALL_PDF',prefix_hex=data[:16].hex())
            else:
                try:item.update(status='BOUNDED_HEADER_INSPECTED',header=inspect_prefix(data))
                except Exception as error:item.update(status='REFUSED_CLASSIC_TIFF_METADATA',error=dict(type=type(error).__name__,message=str(error)),prefix_hex=data[:16].hex())
        rows.append(item)
finally:logger.removeHandler(handler)
target=Path('results/E560/first_headers_and_document_text.json');freeze=Path('data/metadata/E560_output_freeze.json');assert not target.exists() and not freeze.exists();dump(target,dict(fixtures=12,source_metadata=rows,document_pages=doc,no_figures_or_image_pixels_decoded=True,P1=all(r.get('header',{}).get('status')=='FIRST_DIRECTORY_METADATA_PARSED' and all(k in r['header']['fields'] for k in ['width','height','bits_per_sample','samples_per_pixel']) for r in rows if r['identity']!='README')));diag=Path('results/E560/PDF_extraction_diagnostics.txt');diag.write_text(warnings.getvalue(),encoding='utf8');paths=[target.as_posix(),diag.as_posix(),'results/E560/request_summary.json']+[s.as_posix() for s in Path('literature/raw/E560').rglob('*') if s.is_file()];dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_documentary_interpretation_and_independent_audit=True,bindings={s:sha(s) for s in paths}));print(dict(rows=[(x['identity'],x['status']) for x in rows],document_pages=len(doc)))
