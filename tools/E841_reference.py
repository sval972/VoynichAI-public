"""Independent geometry with the separately qualified pixel reference reused."""
from tools.E839_reference_v3 import pixels,aggregate,observation
from tools.E841_identity_reference import identity
def schedule(pages,dpi):
 if not isinstance(pages,list) or pages!=list(range(25,31)) or any(type(p)!=int for p in pages) or type(dpi)!=int or dpi!=144:raise ValueError('fixed section9 window')
 return True
def geometry(source):
 from pypdf import PdfReader
 r=PdfReader(source,strict=True)
 if r.is_encrypted or len(r.pages)!=37:raise ValueError('37 unencrypted pages')
 result=[]
 for number in range(25,31):
  p=r.pages[number-1];a=float(p.mediabox.width);b=float(p.mediabox.height);rot=p.get('/Rotate',0);unit=p.get('/UserUnit',1)
  if type(rot).__name__=='NumberObject':rot=int(rot)
  if type(unit).__name__ in ('NumberObject','FloatObject'):unit=float(unit)
  result.append({'PDF_page':number,'width':a,'height':b,'rotation':rot,'unit':unit,'pixels':pixels(a,b,rot,unit)})
 return {'page_count':37,'pages':result,'aggregate_RGB_bytes':aggregate(result),'DPI':144,'fixed_PDF_pages':list(range(25,31)),'no_text_extraction':True}
