import math
def schedule(pages,dpi):
    if not isinstance(pages,list) or pages!=[16,31] or any(type(x)!=int for x in pages) or type(dpi)!=int or dpi!=400:raise ValueError('two fixed pages at400dpi')
    return True
def pixels(w,h,r,u):
    from decimal import Decimal,ROUND_CEILING
    if any(type(x) not in (int,float) or not math.isfinite(x) or x<=0 for x in [w,h]) or type(r)!=int or r%90 or type(u) not in (int,float) or u!=1:raise ValueError('box/rotation/unit')
    if r%180:w,h=h,w
    shape=[int((Decimal(str(x))*Decimal(400)/Decimal(72)).to_integral_value(rounding=ROUND_CEILING)) for x in [w,h]]
    if math.prod(shape)>24000000:raise ValueError('pixels')
    return shape

def aggregate(rows):
    n=sum(math.prod(row['pixels'])*3 for row in rows)
    if n>384*1024*1024:raise ValueError('RGB total')
    return n
def observation(o,r):
    if not isinstance(o,dict) or any(o.get(k)!=r[k] for k in ['PDF_page','path','sha256','pixels']):return False
    if o.get('view_status') not in ('COMPLETE','PARTIAL','UNREADABLE','TRUNCATED'):return False
    for key in ['printed_page_labels','observations','inferences','unknowns']:
        if not isinstance(o.get(key),list) or any(not isinstance(x,str) for x in o[key]):return False
    literals=o.get('visible_literals')
    return isinstance(literals,list) and all(isinstance(x,dict) and isinstance(x.get('text'),str) and len(x['text'])>0 and isinstance(x.get('role'),str) and x.get('confidence') in ('HIGH','MEDIUM','LOW') for x in literals)
def geometry(source):
    from pypdf import PdfReader
    reader=PdfReader(source,strict=True)
    if reader.is_encrypted or len(reader.pages)!=105:raise ValueError('container')
    rows=[]
    for i in [15,30]:
        page=reader.pages[i];w=float(page.mediabox.width);h=float(page.mediabox.height);r=page.get('/Rotate',0);u=page.get('/UserUnit',1)
        if type(r).__name__=='NumberObject':r=int(r)
        if type(u).__name__ in ['NumberObject','FloatObject']:u=float(u)
        rows.append(dict(PDF_page=i+1,width=w,height=h,rotation=r,unit=u,pixels=pixels(w,h,r,u)))
    return dict(page_count=len(reader.pages),pages=rows,aggregate_RGB_bytes=aggregate(rows),DPI=400,fixed_PDF_pages=[16,31],no_text_extraction=True)

from tools.E828_identity_reference import identity
