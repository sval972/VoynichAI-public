"""MuPDF independently opens same bytes and selected pages; no pypdf/A import."""
import hashlib
def inspect(path,s):
    import pymupdf
    if path.stat().st_size>s['body_cap']:raise ValueError('Source cap')
    with path.open('rb')as f:
        header=f.read(5);f.seek(max(0,path.stat().st_size-1024));ending=f.read()
    if header!=b'%PDF-'or b'%%EOF'not in ending:raise ValueError('Envelope markers')
    with pymupdf.open(path,filetype='pdf')as doc:
        if not doc.is_pdf or doc.is_repaired or doc.needs_pass or doc.is_encrypted:raise ValueError('Container profile')
        kind,value=doc.xref_get_key(-1,'Encrypt')
        if kind!='null':raise ValueError('Encryption dictionary')
        count=doc.page_count
        if type(count)!=int or not 1<=count<=s['page_count_cap']:raise ValueError('Page count')
        selected=[]
        for page in range(1,min(count,s['selected_page_cap'])+1):selected.append(page)
        metadata={}
        for key in ['title','author']:
            value=doc.metadata.get(key)
            if value is not None and(type(value)!=str or len(value)>s['metadata_scalar_cap']or any(55296<=ord(c)<=57343 for c in value)):raise ValueError('Metadata scalar')
            metadata[key]=value
        records=[]
        for ordinal in selected:
            text=doc.load_page(ordinal-1).get_text('text',sort=False)
            if text is None:encoded=None
            else:
                if type(text)!=str or any(55296<=ord(c)<=57343 for c in text):raise ValueError('Text scalar')
                encoded=text.encode('utf-8')
                if len(encoded)>s['page_text_UTF8_cap']:raise ValueError('Page text cap')
            records.append(dict(physical_PDF_page=ordinal,text=text,text_UTF8_bytes=None if encoded is None else len(encoded),text_UTF8_SHA256=None if encoded is None else hashlib.sha256(encoded).hexdigest()))
    return dict(common=dict(page_count=count,selected_physical_pages=selected),private=dict(engine='MuPDF',engine_version=pymupdf.VersionBind,no_repair_profile=True,metadata_as_returned=metadata,pages=records,unselected_pages_text_extracted=0,OCR_or_image_extraction_requested=False,internal_image_processing='NOT_TRACED',full_physical_page_text_completeness='NOT_VERIFIED'))
