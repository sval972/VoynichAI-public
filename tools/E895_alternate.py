"""Separate LEF32 decoder/L2 implementation, no target libraries."""
import struct,math
def decode(raw,rows,cols):
 if type(raw)is not bytes or type(rows)is not int or type(cols)is not int or not 1<=rows<=32 or not 1<=cols<=512 or len(raw)!=rows*cols*4:raise ValueError('BOUNDED_LE_F32_MATRIX')
 values=[x[0]for x in struct.iter_unpack('<f',raw)]
 if any(not math.isfinite(v)for v in values):raise ValueError('FINITE_F32_MATRIX')
 return [values[i:i+cols]for i in range(0,len(values),cols)]
def score(images,texts):
 if not images or not texts or not images[0]or any(len(r)!=len(images[0])for r in images+texts):raise ValueError('EQUAL_NONEMPTY_DIMENSIONS')
 normalized=[]
 for row in images+texts:
  if any(type(x)not in [float,int]or not math.isfinite(x)for x in row):raise ValueError('FINITE_VECTOR')
  length=math.hypot(*row)
  if not math.isfinite(length)or length<=0:raise ValueError('POSITIVE_FINITE_LENGTH')
  normalized.append([x/length for x in row])
 first=normalized[:len(images)];second=normalized[len(images):];return [[math.fsum([a*b for a,b in zip(image,text)])for text in second]for image in first]
