"""MuPDF first-page embedded text only, sort=False; separate witness."""
from tools.E1086_io import valid_text
def extract(path,s):
    import pymupdf
    raw=path.read_bytes();assert raw.startswith(b'%PDF-')and b'%%EOF'in raw[-1024:]
    with pymupdf.open(path)as doc:
        assert doc.is_pdf and not doc.is_repaired and not doc.needs_pass and not doc.is_encrypted and doc.xref_get_key(-1,'Encrypt')[0]=='null'and doc.page_count==s['expected_page_count']
        text=doc[0].get_text('text',sort=False);assert valid_text(text)
    return dict(page_count=s['expected_page_count'],physical_PDF_page=1,text=text,engine='MuPDF',engine_version=pymupdf.VersionBind,profile="page[0].get_text('text', sort=False); no repair")
