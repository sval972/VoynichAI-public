"""One registered second-page embedded-text API, MuPDF; unsorted whole string."""
from tools.E1088_io import valid_text
def extract(path,count):
    import pymupdf
    raw=path.read_bytes();assert raw.startswith(b'%PDF-')and b'%%EOF'in raw[-1024:]
    with pymupdf.open(path)as doc:
        assert doc.is_pdf and not doc.is_repaired and not doc.needs_pass and not doc.is_encrypted and doc.xref_get_key(-1,'Encrypt')[0]=='null'and doc.page_count==count and count>=2;text=doc[1].get_text('text',sort=False);assert valid_text(text)
    return dict(page_count=count,physical_PDF_page=2,text=text,engine='MuPDF',engine_version=pymupdf.VersionBind,profile="page[1].get_text('text', sort=False); no repair")
