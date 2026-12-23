import math
def schedule(pages,dpi):
    if not isinstance(pages,list) or pages!=[33,34,35,36,37,38,39,40,41,42,43,44,45] or any(type(x)!=int for x in pages) or type(dpi)!=int or dpi!=216:raise ValueError('thirteen fixed pages at216dpi')
    return True
def pixels(w,h,r,u):
    for x in [w,h]:
        if isinstance(x,bool) or not isinstance(x,(float,int)) or not math.isfinite(x) or x<=0:raise ValueError('box')
    if type(r)!=int or r%90!=0 or type(u) not in (int,float) or u!=1:raise ValueError('rotation/unit')
    if r%180:w,h=h,w
    shape=[math.ceil(3*w),math.ceil(3*h)]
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
    if reader.is_encrypted or len(reader.pages)!=49:raise ValueError('container')
    rows=[]
    for i in [32,33,34,35,36,37,38,39,40,41,42,43,44]:
        page=reader.pages[i];w=float(page.mediabox.width);h=float(page.mediabox.height);r=page.get('/Rotate',0);u=page.get('/UserUnit',1)
        if type(r).__name__=='NumberObject':r=int(r)
        if type(u).__name__ in ['NumberObject','FloatObject']:u=float(u)
        rows.append(dict(PDF_page=i+1,width=w,height=h,rotation=r,unit=u,pixels=pixels(w,h,r,u)))
    return dict(page_count=len(reader.pages),pages=rows,aggregate_RGB_bytes=aggregate(rows),DPI=216,fixed_PDF_pages=[33,34,35,36,37,38,39,40,41,42,43,44,45],no_text_extraction=True)

def retained_identity(a,o,h):
    anchors=a.get('identity_anchors',[]);expected={'title':'WORK_TITLE','author':'AUTHOR','date':'DATE'}
    if a.get('P0')!='PASS_SCOPED_PROVENANCE' or a.get('P1')!='PRINTED_IDENTITY_SUPPORTED' or a.get('source_sha256')!=h or len(anchors)!=3 or o.get('PDF_page')!=3:return 'PARTIAL_OR_UNKNOWN',anchors
    got={}
    for item in anchors:
        key=item.get('field');index=item.get('literal_index')
        if key not in expected or key in got or type(index)!=int or not 0<=index<len(o.get('visible_literals',[])) or item.get('PDF_page')!=3:return 'PARTIAL_OR_UNKNOWN',anchors
        v=o['visible_literals'][index]
        if v.get('role')!=expected[key] or not isinstance(v.get('text'),str) or not v['text'] or item.get('value')!=v['text'] or item.get('confidence')!='HIGH' or v.get('confidence')!='HIGH':return 'PARTIAL_OR_UNKNOWN',anchors
        got[key]=v['text']
    return ('PRIOR_PRINTED_IDENTITY_RETAINED' if set(got)==set(expected) else 'PARTIAL_OR_UNKNOWN'),anchors
