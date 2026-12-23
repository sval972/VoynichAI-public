"""Separate pdfminer page-tree/outline mapping; no producer import."""
def inspect(source):
 from pdfminer.pdfparser import PDFParser
 from pdfminer.pdfdocument import PDFDocument,PDFNoOutlines,PDFDestinationNotFound
 from pdfminer.pdfpage import PDFPage
 from pdfminer.pdftypes import PDFObjRef,resolve1
 from pdfminer.psparser import PSLiteral,literal_name
 with open(source,'rb') as fh:
  doc=PDFDocument(PDFParser(fh));pages=list(PDFPage.create_pages(doc))
  if doc.encryption is not None or len(pages)!=37:raise ValueError('container identity')
  ids={page.pageid:i+1 for i,page in enumerate(pages)};rows=[];total=0
  def locate(dest,action):
   d=dest
   if d is None and action is not None:
    act=resolve1(action)
    if not isinstance(act,dict) or literal_name(act.get('S'))!='GoTo':return None,'UNKNOWN_EXTERNAL_OR_UNSUPPORTED_ACTION'
    d=act.get('D')
   for _ in range(16):
    d=resolve1(d)
    if isinstance(d,dict):d=d.get('D');continue
    if isinstance(d,PSLiteral):d=literal_name(d)
    if isinstance(d,(str,bytes)):
     try:d=doc.get_dest(d);continue
     except (KeyError,ValueError,PDFDestinationNotFound):return None,'UNKNOWN_NAMED_DESTINATION'
    if isinstance(d,(list,tuple)) and d:
     first=d[0]
     page=ids.get(first.objid) if isinstance(first,PDFObjRef) else first+1 if type(first) is int and 0<=first<37 else None
     return page,'RESOLVED_LOCAL_PAGE' if page is not None else 'UNKNOWN_DESTINATION'
    return None,'UNKNOWN_DESTINATION'
   return None,'UNKNOWN_CYCLIC_OR_DEEP_DESTINATION'
  try:
   for level,title,dest,action,se in doc.get_outlines():
    if type(level) is not int or not 1<=level<=12 or not isinstance(title,str) or len(title)>500 or len(rows)>=200:raise ValueError('outline limits')
    total+=len(title)
    if total>20000:raise ValueError('total title characters')
    page,status=locate(dest,action)
    typ=type(dest).__name__;diagnostic=repr(dest) if isinstance(dest,(list,tuple,str,bytes,PDFObjRef)) or dest is None else '<'+typ+':shallow metadata only>'
    rows.append(dict(index=len(rows),level=level,title=title,title_source_type=type(title).__name__,PDF_page=page,destination_status=status,destination_diagnostic=dict(type=typ,representation=diagnostic[:2000],truncated=len(diagnostic)>2000,scope='DESTINATION_METADATA_ONLY')))
  except PDFNoOutlines:pass
 return dict(page_count=37,unencrypted=True,complete=True,outline_rows=rows,total_title_characters=total,metadata_only=True,no_body_or_image_interpreter=True,parser='pdfminer')
