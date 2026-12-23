from io import BytesIO
import zlib
from tools.E1010_PNG_A import inspect
from tools.E1012_io import Invalid,Unsupported
ALLOWED={'IHDR','IDAT','IEND','bKGD','gAMA','sRGB','pHYs','tEXt','tIME'}
def decode(raw,expected=None):
 try:
  meta=inspect(raw)
  if meta['prediction_pass'] is False:raise Invalid('structure')
  if meta['prediction_pass'] is None:raise Unsupported('structure')
  h=meta['IHDR'];w,ht=h['width'],h['height']
  if h!={'width':w,'height':ht,'bit_depth':1,'color_type':0,'compression':0,'filter':0,'interlace':0} or max(w,ht)>128:raise Unsupported('layout')
  if expected is not None and (w,ht)!=expected:raise Unsupported('expected_dimensions')
  if any(c['type'] not in ALLOWED for c in meta['chunks']):raise Unsupported('chunk')
  payload=b''.join(raw[c['offset']+8:c['offset']+8+c['bytes']] for c in meta['chunks'] if c['type']=='IDAT');stride=(w+7)//8;need=ht*(stride+1);inflater=zlib.decompressobj();data=inflater.decompress(payload,need+1)
  if len(data)>need:raise Unsupported('inflate_overflow')
  if not inflater.eof or inflater.unconsumed_tail or inflater.unused_data or len(data)!=need:raise Invalid('stream')
  filters=bytes(data[y*(stride+1)] for y in range(ht))
  if any(f>4 for f in filters):raise Invalid('filter')
  try:from PIL import Image
  except ImportError:raise Unsupported('Pillow_unavailable')
  with Image.open(BytesIO(raw)) as image:
   if image.format!='PNG' or image.mode!='1' or image.size!=(w,ht):raise Unsupported('Pillow_mode')
   image.load();packed=image.tobytes();plane=bytearray()
   for y in range(ht):
    for x in range(w):
     v=image.getpixel((x,y))
     if v not in (0,255):raise Invalid('Pillow_sample')
     plane.append(0 if v==0 else 1)
  if len(packed)!=ht*stride:raise Invalid('Pillow_packed_length')
  return dict(condition=True,width=w,height=ht,plane=bytes(plane),packed=packed,filters=filters,error=None)
 except Unsupported as e:return dict(condition=None,error=str(e))
 except (Invalid,zlib.error,OSError,SyntaxError,ValueError) as e:return dict(condition=False,error=type(e).__name__+':'+str(e))
