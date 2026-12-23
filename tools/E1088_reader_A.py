"""One registered second-page embedded-text API, pypdf strict; preserve whole string."""
from tools.E1088_io import valid_text
def extract(path,count):
    from pypdf import PdfReader,__version__
    raw=path.read_bytes();assert raw.startswith(b'%PDF-')and b'%%EOF'in raw[-1024:]
    with path.open('rb')as f:
        doc=PdfReader(f,strict=True);assert not doc.is_encrypted and len(doc.pages)==count and count>=2;text=doc.pages[1].extract_text();assert valid_text(text)
    return dict(page_count=count,physical_PDF_page=2,text=text,engine='pypdf',engine_version=__version__,profile='strict=True; page[1].extract_text()')
