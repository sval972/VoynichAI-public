"""pypdf strict container and first fixed embedded-text pages; no image extraction."""
import hashlib
def inspect(path,s):
    from pypdf import PdfReader
    raw=path.read_bytes();assert len(raw)<=s['body_cap']and raw.startswith(b'%PDF-')and b'%%EOF'in raw[-1024:]
    reader=PdfReader(path,strict=True);assert not reader.is_encrypted;n=len(reader.pages);assert type(n)is int and 1<=n<=s['page_count_cap'];ordinals=list(range(1,min(n,s['selected_page_cap'])+1));meta={};info=reader.metadata
    for key,name in [('/Title','title'),('/Author','author')]:
        value=None if info is None else info.get(key)
        if value is not None:assert isinstance(value,str)and len(value)<=s['metadata_scalar_cap']and all(not 0xD800<=ord(c)<=0xDFFF for c in value);value=str(value)
        meta[name]=value
    pages=[]
    for ordinal in ordinals:
        text=reader.pages[ordinal-1].extract_text(extraction_mode='plain')
        if text is None:data=None
        else:
            assert type(text)is str and all(not 0xD800<=ord(c)<=0xDFFF for c in text);data=text.encode('utf8');assert len(data)<=s['page_text_UTF8_cap']
        pages.append(dict(physical_PDF_page=ordinal,text=text,text_UTF8_bytes=None if data is None else len(data),text_UTF8_SHA256=None if data is None else hashlib.sha256(data).hexdigest()))
    import pypdf
    return dict(common=dict(page_count=n,selected_physical_pages=ordinals),private=dict(engine='pypdf',engine_version=pypdf.__version__,strict_reader=True,metadata_as_returned=meta,pages=pages,unselected_pages_text_extracted=0,OCR_or_image_extraction_requested=False,internal_image_processing='NOT_TRACED',full_physical_page_text_completeness='NOT_VERIFIED'))
