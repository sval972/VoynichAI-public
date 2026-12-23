import zlib
from tools.E1010_PNG_B import inspect
from tools.E1012_io import Invalid,Unsupported
def decode(raw,expected=None):
 try:
  meta=inspect(raw);flag=meta['prediction_pass']
  if flag is None:raise Unsupported('structure')
  if flag is False:raise Invalid('structure')
  info=meta['IHDR'];w=info['width'];height=info['height']
  if info['bit_depth']!=1 or info['color_type']!=0 or info['compression']!=0 or info['filter']!=0 or info['interlace']!=0 or w>128 or height>128:raise Unsupported('layout')
  if expected is not None and (w,height)!=expected:raise Unsupported('expected_dimensions')
  for c in meta['chunks']:
   if c['type'] not in ['IHDR','IDAT','IEND','bKGD','gAMA','sRGB','pHYs','tEXt','tIME']:raise Unsupported('chunk')
  row_bytes=(w+7)//8;required=height*(1+row_bytes);engine=zlib.decompressobj();parts=[];total=0
  for c in meta['chunks']:
   if c['type']=='IDAT':
    block=raw[c['offset']+8:c['offset']+8+c['bytes']];piece=engine.decompress(block,required+1-total);parts.append(piece);total+=len(piece)
    if total>required:raise Unsupported('inflate_overflow')
    if engine.unconsumed_tail or engine.unused_data:raise Invalid('stream')
  if not engine.eof or total!=required:raise Invalid('stream')
  data=b''.join(parts);previous=[0]*row_bytes;rows=bytearray();pixels=bytearray();filters=bytearray();cursor=0
  for y in range(height):
   kind=data[cursor];cursor+=1;filters.append(kind)
   if kind>4:raise Invalid('filter')
   current=[]
   for col in range(row_bytes):
    left=current[col-1] if col else 0;above=previous[col];diagonal=previous[col-1] if col else 0
    if kind==0:predictor=0
    elif kind==1:predictor=left
    elif kind==2:predictor=above
    elif kind==3:predictor=(left+above)//2
    else:
     value=left+above-diagonal;da=abs(value-left);db=abs(value-above);dc=abs(value-diagonal);predictor=left if da<=db and da<=dc else above if db<=dc else diagonal
    current.append((data[cursor]+predictor)&255);cursor+=1
   rows.extend(current)
   for x in range(w):pixels.append((current[x//8]>>(7-x%8))&1)
   previous=current
  if cursor!=len(data):raise Invalid('accounting')
  return dict(condition=True,width=w,height=height,plane=bytes(pixels),packed=bytes(rows),filters=bytes(filters),error=None)
 except Unsupported as e:return dict(condition=None,error=str(e))
 except (Invalid,zlib.error,ValueError,IndexError) as e:return dict(condition=False,error=type(e).__name__+':'+str(e))
