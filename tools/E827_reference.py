"""Independent pdfminer image-attribute/CTM callback, no producer import."""
import math
from contextlib import contextmanager
class Unsupported(ValueError):pass
def n(v):
 if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v):raise Unsupported('NUMBER')
 return float(v)
def positive_integer(v):
 a=n(v)
 if a<=0 or int(a)!=a:raise Unsupported('IMAGE_SIZE')
 return int(a)
def metrics(m,w,h):
 if len(m)!=6:raise Unsupported('MATRIX')
 a,b,c,d,e,f=[n(x) for x in m];lx=(a*a+b*b)**.5;ly=(c*c+d*d)**.5
 if lx==0 or ly==0 or a*d==b*c:raise Unsupported('SINGULAR_TRANSFORM')
 values=[positive_integer(w)*72/lx,positive_integer(h)*72/ly]
 if not all(math.isfinite(x) and x>0 for x in values):raise Unsupported('SAMPLING_RANGE')
 return [lx,ly],values

@contextmanager
def no_image_decode():
 from pdfminer.pdftypes import PDFStream
 old=PDFStream.get_data;counts={'image_decode_attempts':0}
 def guarded(self):
  subtype=self.get('Subtype')
  if getattr(subtype,'name',None)=='Image':counts['image_decode_attempts']+=1;raise Unsupported('IMAGE_DECODE_FORBIDDEN')
  data=old(self)
  if len(data)>1048576:raise Unsupported('DECODED_STREAM_CAP')
  return data
 PDFStream.get_data=guarded
 try:yield counts
 finally:PDFStream.get_data=old

def inspect(source):
 from pdfminer.pdfdevice import PDFDevice
 from pdfminer.pdfinterp import PDFResourceManager,PDFPageInterpreter
 from pdfminer.pdfparser import PDFParser
 from pdfminer.pdfdocument import PDFDocument
 from pdfminer.pdfpage import PDFPage
 from pdfminer.pdftypes import resolve1,stream_value
 from pdfminer.psparser import literal_name
 from pdfminer import settings
 import logging
 logging.getLogger('pdfminer').setLevel(logging.ERROR)
 out={'status':'UNKNOWN','pages':[],'images':[],'selected_pages':[16,31],'source_page_count':None,'reason':None,'image_decode_attempts':0,'no_pixel_arrays_or_text_operands_used':True}
 class Device(PDFDevice):
  def __init__(self,rm):super().__init__(rm);self.page_id=None;self.stack=[];self.start=0;self.form_calls=0;self.depth=0;self.active=set()
  def begin_figure(self,name,bbox,matrix):self.stack.append(self.ctm)
  def end_figure(self,name):self.ctm=self.stack.pop()
  def render_string(self,*args,**kw):pass
  def render_image(self,name,stream):
   if type(stream.objid) is not int or type(stream.genno) is not int:raise Unsupported('UNKNOWN_IMAGE_OBJECT_ID')
   w=positive_integer(resolve1(stream['Width']));h=positive_integer(resolve1(stream['Height']));b=resolve1(stream.get('BitsPerComponent'));bits=None if b is None else positive_integer(b)
   m=list(self.ctm);lengths,ppi=metrics(m,w,h)
   if len(out['images'])-self.start>=32:raise Unsupported('IMAGE_COUNT_CAP')
   out['images'].append({'PDF_page':self.page_id,'occurrence':len(out['images'])-self.start,'object_id':[stream.objid,stream.genno],'width':w,'height':h,'bits':bits,'matrix':m,'axis_points':lengths,'effective_ppi':ppi})
 class Interpreter(PDFPageInterpreter):
  def do_Do(self,arg):
   name=literal_name(arg)
   if name not in self.xobjmap:raise Unsupported('UNKNOWN_XOBJECT')
   obj=stream_value(self.xobjmap[name]);kind=getattr(obj.get('Subtype'),'name',None)
   if kind not in ['Image','Form']:raise Unsupported('UNSUPPORTED_XOBJECT')
   if kind=='Form':
    device=self.device;device.form_calls+=1;device.depth+=1;identity=(obj.objid,obj.genno)
    if device.form_calls>64 or device.depth>8 or identity in device.active:raise Unsupported('FORM_LIMIT_OR_CYCLE')
    device.active.add(identity)
    try:super().do_Do(arg)
    finally:device.active.remove(identity);device.depth-=1
   else:super().do_Do(arg)
 old_strict=settings.STRICT;settings.STRICT=True
 with no_image_decode() as counts:
  try:
   with open(source,'rb') as f:
    document=PDFDocument(PDFParser(f));pages=list(PDFPage.create_pages(document));out['source_page_count']=len(pages)
    if len(pages)!=105 or document.encryption:raise Unsupported('CONTAINER_NOT_READY')
    rm=PDFResourceManager(caching=False);device=Device(rm);interp=Interpreter(rm,device)
    for page_id in [16,31]:
     page=pages[page_id-1];unit=n(resolve1(page.attrs.get('UserUnit',1)));rotation=n(page.rotate)
     if unit!=1 or rotation!=int(rotation) or int(rotation)%90:raise Unsupported('PAGE_UNIT_OR_ROTATION')
     out['pages'].append({'PDF_page':page_id,'media_box':[n(x) for x in page.mediabox],'rotation':int(rotation)%360,'unit':unit})
     device.page_id=page_id;device.start=len(out['images']);device.form_calls=0;device.depth=0;device.active=set();interp.process_page(page)
     if len(out['images'])==device.start:raise Unsupported('NO_SUPPORTED_IMAGE_ON_SELECTED_PAGE')
   out['status']='READY'
  except Unsupported as e:out['reason']=str(e)
  finally:out['image_decode_attempts']=counts['image_decode_attempts'];settings.STRICT=old_strict
 return out

def internally_consistent(v):
 try:
  if v['status'] not in ['READY','UNKNOWN'] or v['selected_pages']!=[16,31] or type(v['images'])!=list or type(v['image_decode_attempts'])!=int or v['image_decode_attempts']<0 or v['no_pixel_arrays_or_text_operands_used'] is not True:return False
  if v['status']=='READY' and (v['reason'] is not None or v['image_decode_attempts'] or v['source_page_count']!=105):return False
  if v['status']=='UNKNOWN' and (type(v['reason'])!=str or not v['reason']):return False
  if type(v['pages'])!=list or len(v['pages'])>2:return False
  for expected,page in zip([16,31],v['pages']):
   if type(page['PDF_page'])!=int or page['PDF_page']!=expected or len(page['media_box'])!=4 or any(not math.isfinite(n(x)) for x in page['media_box']) or page['unit']!=1:return False
  counts={16:0,31:0};last=16
  for row in v['images']:
   page=row['PDF_page']
   if type(page)!=int or page not in [16,31] or page<last or type(row['occurrence'])!=int or row['occurrence']!=counts[page] or counts[page]>=32:return False
   last=page;counts[page]+=1
   if type(row['object_id'])!=list or len(row['object_id'])!=2 or any(type(x)!=int for x in row['object_id']) or row['object_id'][0]<1 or row['object_id'][1]<0:return False
   if type(row['width'])!=int or type(row['height'])!=int or row['bits'] is not None and type(row['bits'])!=int:return False
   if row['bits'] is not None and row['bits']<=0:return False
   lengths,ppi=metrics(row['matrix'],row['width'],row['height'])
   if any(type(row[key])!=list or len(row[key])!=2 or any(n(x)<=0 for x in row[key]) for key in ['axis_points','effective_ppi']):return False
   if any(abs(x-y)>1e-6 for key,expected in [('axis_points',lengths),('effective_ppi',ppi)] for x,y in zip(row[key],expected)):return False
  if v['status']=='READY' and (len(v['pages'])!=2 or not all(counts.values())):return False
  return True
 except (KeyError,TypeError,ValueError,IndexError):return False

def compare(producer,reference):
 assert internally_consistent(producer) and internally_consistent(reference),'internally inconsistent metadata'
 reasons=[]
 if producer['status']!='READY' or reference['status']!='READY':reasons.append('READER_NOT_READY')
 if producer['source_page_count']!=reference['source_page_count']:reasons.append('PAGE_COUNT_DISAGREEMENT')
 if len(producer['pages'])!=len(reference['pages']):reasons.append('FRAME_COUNT_DISAGREEMENT')
 else:
  for a,b in zip(producer['pages'],reference['pages']):
   if any(a[k]!=b[k] for k in ['PDF_page','rotation','unit']) or len(a['media_box'])!=4 or len(b['media_box'])!=4 or any(abs(x-y)>1e-6 for x,y in zip(a['media_box'],b['media_box'])):reasons.append('FRAME_DISAGREEMENT')
 if len(producer['images'])!=len(reference['images']):reasons.append('IMAGE_OCCURRENCE_COUNT_DISAGREEMENT')
 else:
  for a,b in zip(producer['images'],reference['images']):
   if any(a[k]!=b[k] for k in ['PDF_page','occurrence','object_id','width','height','bits']):reasons.append('IMAGE_IDENTITY_DISAGREEMENT')
   if any(abs(x-y)>1e-6 for key in ['axis_points','effective_ppi'] for x,y in zip(a[key],b[key])):reasons.append('PLACEMENT_SAMPLING_DISAGREEMENT')
 if any(not any(r['PDF_page']==i for r in producer['images']) for i in [16,31]):reasons.append('EMPTY_SELECTED_PAGE')
 profiles=[]
 if not reasons:
  for r in reference['images']:
   states=['NOMINAL_SAMPLING_MATCH' if abs(x-216)<=1e-6 else 'METADATA_SUGGESTS_DOWNSAMPLING' if x>216 else 'METADATA_SUGGESTS_UPSAMPLING' for x in r['effective_ppi']]
   profiles.append({'PDF_page':r['PDF_page'],'occurrence':r['occurrence'],'object_id':r['object_id'],'effective_ppi':r['effective_ppi'],'at216dpi':states})
 return {'P1':'SOURCE_IMAGE_METADATA_RECONCILED' if not reasons else 'SOURCE_SAMPLING_PARTIAL_OR_UNKNOWN','reasons':sorted(set(reasons)),'sampling_profiles':profiles,'no_source_view_or_quality_claim':True}
