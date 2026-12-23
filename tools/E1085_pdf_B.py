"""Independent MuPDF container and full geometry inventory; no pypdf/A imports."""
import math
def inspect(path,s):
    import pymupdf
    if path.stat().st_size>s['body_cap']:raise ValueError('Source cap')
    with path.open('rb')as stream:
        header=stream.read(5);stream.seek(max(0,path.stat().st_size-1024));last=stream.read()
    if header!=b'%PDF-'or b'%%EOF'not in last:raise ValueError('Envelope')
    inventory=[]
    with pymupdf.open(path,filetype='pdf')as doc:
        if not doc.is_pdf or doc.is_repaired or doc.needs_pass or doc.is_encrypted:raise ValueError('Container profile')
        kind,value=doc.xref_get_key(-1,'Encrypt')
        if kind!='null':raise ValueError('Encryption dictionary')
        n=doc.page_count
        if type(n)!=int or not 1<=n<=s['page_count_cap']:raise ValueError('Page cap')
        for ordinal in range(1,n+1):
            page=doc.load_page(ordinal-1);box=page.mediabox;points=[float(box.x0),float(box.y0),float(box.x1),float(box.y1)]
            if any(not math.isfinite(x)or abs(x)>s['coordinate_abs_cap']for x in points)or points[2]<=points[0]or points[3]<=points[1]:raise ValueError('Geometry')
            angle=page.rotation
            if type(angle)!=int or not -3600<=angle<=3600 or angle%90:raise ValueError('Rotation')
            inventory.append({'physical_PDF_page':ordinal,'media_box_as_returned':points,'rotation_as_returned':angle,'rotation_presence':'NOT_VERIFIED_HIGH_LEVEL_EFFECTIVE_VALUE'})
    return {'common':{'format':'PDF','page_count':n,'encrypted':False},'private':{'engine':'MuPDF','engine_version':pymupdf.VersionBind,'no_repair_profile':True,'coordinate_convention':'MuPDF page.mediabox and page.rotation; no transform','pages':inventory,'text_or_metadata_strings_extracted':0,'image_render_or_attachment_APIs_called':False,'internal_parser_activity':'NOT_TRACED'}}
