def boxes(w,h):
 if type(w)is not int or type(h)is not int or min(w,h)<=0:raise ValueError('POSITIVE_DIMENSIONS')
 return [(65*w//100,0,w,(15*h+99)//100),(0,87*h//100,w,h)]
def producer(raw,w,h):
 rectangles=boxes(w,h)
 if type(raw)is not bytes or len(raw)!=w*h*3:raise ValueError('EXACT_RGB_PAYLOAD')
 out=bytearray(raw)
 for x0,y0,x1,y1 in rectangles:
  stripe=b'\xff'*(3*(x1-x0))
  for y in range(y0,y1):out[(y*w+x0)*3:(y*w+x1)*3]=stripe
 return bytes(out)
def reference(raw,width,height):
 if type(width)is not int or type(height)is not int or width<=0 or height<=0 or type(raw)is not bytes or len(raw)!=3*width*height:raise ValueError('RGB_DIMENSIONS')
 result=bytearray(raw);right=(width*65)//100;upper=-((-height*15)//100);bottom=(height*87)//100
 for offset in range(0,len(result),3):
  y,x=divmod(offset//3,width)
  if (x>=right and y<upper)or y>=bottom:result[offset:offset+3]=b'\xff\xff\xff'
 return bytes(result)
def verify(original,masked,w,h):
 boxes(w,h)
 if not len(original)==len(masked)==w*h*3:raise ValueError('RGB_LENGTH')
 for y in range(h):
  for x in range(w):
   pos=3*(y*w+x);inside=(x>=65*w//100 and y<(15*h+99)//100)or y>=87*h//100
   if masked[pos:pos+3]!=(b'\xff'*3 if inside else original[pos:pos+3]):raise ValueError('EXACT_WHITE_OR_UNCHANGED_OUTSIDE')
 return True
