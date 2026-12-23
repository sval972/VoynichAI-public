"""Strict pypdf first-page embedded text only; no other-page text API."""
from tools.E1086_io import valid_text
def extract(path,s):
    from pypdf import PdfReader,__version__
    raw=path.read_bytes();assert raw.startswith(b'%PDF-')and b'%%EOF'in raw[-1024:]
    with path.open('rb')as f:
        doc=PdfReader(f,strict=True);assert not doc.is_encrypted and len(doc.pages)==s['expected_page_count']
        text=doc.pages[0].extract_text();assert valid_text(text)
    return dict(page_count=s['expected_page_count'],physical_PDF_page=1,text=text,engine='pypdf',engine_version=__version__,profile='strict=True; page[0].extract_text()')
