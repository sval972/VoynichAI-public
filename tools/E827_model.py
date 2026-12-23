"""pypdf graphics metadata only. Image-stream decoding is forbidden."""
import math
from contextlib import contextmanager
PAGES=[16,31];IDENTITY=(1,0,0,1,0,0)
class Unsupported(ValueError):pass
def num(v):
 if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v):raise Unsupported('NONFINITE_OR_NONNUMERIC')
 return float(v)
def dimension(v):
 x=num(v)
 if x<=0 or x!=int(x):raise Unsupported('IMAGE_DIMENSION')
 return int(x)
def matrix(v):
 if not isinstance(v,(list,tuple)) or len(v)!=6:raise Unsupported('MATRIX_SCHEMA')
 return tuple(num(x) for x in v)
def multiply(a,z):
 a,b,c,d,e,f=matrix(a);g,h,i,j,k,l=matrix(z)
 return (a*g+c*h,b*g+d*h,a*i+c*j,b*i+d*j,a*k+c*l+e,b*k+d*l+f)
def axes(m):
 a,b,c,d,e,f=matrix(m);x=math.hypot(a,b);y=math.hypot(c,d)
 if min(x,y)<=0 or a*d-b*c==0:raise Unsupported('SINGULAR_TRANSFORM')
 return [x,y]
def sampling(width,height,m):
 wh=[dimension(width),dimension(height)];lengths=axes(m)
 values=[72*n/d for n,d in zip(wh,lengths)]
 if not all(math.isfinite(x) and x>0 for x in values):raise Unsupported('SAMPLING_RANGE')
 return values

@contextmanager
def no_image_decode():
 from pypdf.generic import EncodedStreamObject,DecodedStreamObject
 saved=[];counts={'image_decode_attempts':0,'nonimage_stream_reads':0}
 for cls in [EncodedStreamObject,DecodedStreamObject]:
  old=cls.get_data;saved.append((cls,old))
  def guarded(self,*a,_old=old,**kw):
   if self.get('/Subtype')=='/Image':counts['image_decode_attempts']+=1;raise Unsupported('IMAGE_DECODE_FORBIDDEN')
   value=_old(self,*a,**kw);counts['nonimage_stream_reads']+=1
   if len(value)>1048576:raise Unsupported('DECODED_STREAM_CAP')
   return value
  cls.get_data=guarded
 try:yield counts
 finally:
  for cls,old in saved:cls.get_data=old

def inspect(source):
 from pypdf import PdfReader
 from pypdf.generic import ContentStream,IndirectObject
 out=dict(status='UNKNOWN',pages=[],images=[],selected_pages=PAGES,source_page_count=None,reason=None,image_decode_attempts=0,no_pixel_arrays_or_text_operands_used=True)
 with no_image_decode() as counters:
  try:
   reader=PdfReader(source,strict=True);out['source_page_count']=len(reader.pages)
   if reader.is_encrypted or len(reader.pages)!=105:raise Unsupported('CONTAINER_NOT_READY')
   for page_id in PAGES:
    page=reader.pages[page_id-1];unit=num(page.get('/UserUnit',1));rotate=num(page.get('/Rotate',0))
    if unit!=1 or rotate!=int(rotate) or int(rotate)%90:raise Unsupported('PAGE_UNIT_OR_ROTATION')
    out['pages'].append(dict(PDF_page=page_id,media_box=[num(x) for x in page.mediabox],rotation=int(rotate)%360,unit=unit))
    start=len(out['images']);form_calls=0
    def walk(stream,resources,ctm,depth,active):
     nonlocal form_calls
     content=ContentStream(stream,reader);state=ctm;stack=[]
     for operands,operator in content.operations:
      if operator==b'q':stack.append(state)
      elif operator==b'Q':
       if not stack:raise Unsupported('UNBALANCED_GRAPHICS_STATE')
       state=stack.pop()
      elif operator==b'cm':state=multiply(state,matrix(operands))
      elif operator==b'INLINE IMAGE':raise Unsupported('INLINE_IMAGE')
      elif operator==b'Do':
       if len(operands)!=1:raise Unsupported('DO_OPERAND')
       xobjects=resources.get('/XObject',{}).get_object() if hasattr(resources.get('/XObject',{}),'get_object') else resources.get('/XObject',{})
       if operands[0] not in xobjects:raise Unsupported('UNKNOWN_XOBJECT')
       ref=xobjects.raw_get(operands[0]) if hasattr(xobjects,'raw_get') else xobjects[operands[0]]
       obj=ref.get_object() if hasattr(ref,'get_object') else ref;kind=obj.get('/Subtype')
       if kind=='/Image':
        if not isinstance(ref,IndirectObject):raise Unsupported('UNKNOWN_IMAGE_OBJECT_ID')
        w=dimension(obj.get('/Width'));h=dimension(obj.get('/Height'));bpc=obj.get('/BitsPerComponent');bits=None if bpc is None else dimension(bpc)
        lengths=axes(state);ppi=sampling(w,h,state)
        if len(out['images'])-start>=32:raise Unsupported('IMAGE_COUNT_CAP')
        out['images'].append(dict(PDF_page=page_id,occurrence=len(out['images'])-start,object_id=[ref.idnum,ref.generation],width=w,height=h,bits=bits,matrix=list(state),axis_points=lengths,effective_ppi=ppi))
       elif kind=='/Form':
        form_calls+=1
        if form_calls>64 or depth>=8:raise Unsupported('FORM_LIMIT')
        identity=(ref.idnum,ref.generation) if isinstance(ref,IndirectObject) else id(obj)
        if identity in active:raise Unsupported('FORM_CYCLE')
        child_resources=obj.get('/Resources',resources);child_resources=child_resources.get_object() if hasattr(child_resources,'get_object') else child_resources
        walk(obj,child_resources,multiply(state,matrix(obj.get('/Matrix',IDENTITY))),depth+1,active|{identity})
       else:raise Unsupported('UNSUPPORTED_XOBJECT')
     if stack:raise Unsupported('UNBALANCED_GRAPHICS_STATE')
    resources=page.get('/Resources',{});resources=resources.get_object() if hasattr(resources,'get_object') else resources
    contents=page.get_contents()
    if contents is not None:walk(contents,resources,IDENTITY,0,set())
    if len(out['images'])==start:raise Unsupported('NO_SUPPORTED_IMAGE_ON_SELECTED_PAGE')
   out['status']='READY'
  except Unsupported as e:out['reason']=str(e)
  finally:out['image_decode_attempts']=counters['image_decode_attempts']
 return out
