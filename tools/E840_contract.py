"""Producer outline metadata only; never interpret page content."""
def inspect(source):
 from pypdf import PdfReader
 reader=PdfReader(source,strict=True)
 if reader.is_encrypted or len(reader.pages)!=37:raise ValueError('37 unencrypted pages required')
 rows=[];total=0
 def walk(items,level):
  nonlocal total
  if level>12:raise ValueError('outline depth')
  for obj in items:
   if isinstance(obj,list):walk(obj,level+1);continue
   title=obj.get('/Title');title_type=type(title).__name__
   if not isinstance(title,str) or len(title)>500:raise ValueError('title type/bound')
   total+=len(title)
   if total>20000 or len(rows)>=200:raise ValueError('outline count/title bound')
   page=None;status='UNKNOWN_DESTINATION'
   try:
    page=reader.get_destination_page_number(obj)
    if type(page) is int and 0<=page<37:page+=1;status='RESOLVED_LOCAL_PAGE'
    else:page=None
   except (KeyError,ValueError,TypeError,AttributeError):pass
   raw=obj.get('/Page');typ=type(raw).__name__
   diagnostic=repr(raw) if typ in ['IndirectObject','NumberObject','NullObject','int','NoneType','str','TextStringObject'] else '<'+typ+':shallow metadata only>'
   rows.append(dict(index=len(rows),level=level,title=str(title),title_source_type=title_type,PDF_page=page,destination_status=status,destination_diagnostic=dict(type=typ,representation=diagnostic[:2000],truncated=len(diagnostic)>2000,scope='SHALLOW_PAGE_REFERENCE_ONLY')))
 walk(reader.outline,1)
 return dict(page_count=37,unencrypted=True,complete=True,outline_rows=rows,total_title_characters=total,metadata_only=True,no_body_or_image_interpreter=True,parser='pypdf')
def common(v):
 assert v['complete'] is True and v['unencrypted'] is True and type(v['page_count']) is int and v['page_count']==37 and v['metadata_only'] is True and v['no_body_or_image_interpreter'] is True
 rows=v['outline_rows'];assert type(rows) is list and len(rows)<=200
 out=[];total=0
 for j,r in enumerate(rows):
  assert type(r['index']) is int and r['index']==j and type(r['level']) is int and 1<=r['level']<=12 and type(r['title']) is str and len(r['title'])<=500
  total+=len(r['title']);page=r['PDF_page'];assert page is None or type(page) is int and 1<=page<=37
  assert (page is not None)==(r['destination_status']=='RESOLVED_LOCAL_PAGE')
  out.append(dict(level=r['level'],title=r['title'],PDF_page=page))
 assert total==v['total_title_characters']<=20000
 return dict(page_count=37,rows=out)
def compare(a,b):
 x,y=common(a),common(b);agree=x==y
 ready=agree and all(r['PDF_page'] is not None for r in x['rows'])
 p1=('OUTLINE_MAP_METADATA_ONLY' if x['rows'] else 'EMPTY_OUTLINE_METADATA') if ready else 'NOT_READY_OR_UNKNOWN'
 return dict(P1=p1,P2='SECTION_LOCATION_LEAD_ONLY',P3='DOCUMENT_METHOD_AND_NATIVE_NOT_READY',exact_ordered_projection_agreement=agree,common_map=x if ready else None,document_or_method_or_native_admitted=False)
