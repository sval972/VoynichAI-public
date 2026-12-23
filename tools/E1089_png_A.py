import hashlib,struct,zlib
def png(b):
 if len(b)>2097152 or b[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('PNGsignature/cap')
 p=8;names=[];dimensions=None;seen=False;ended=False
 while p<len(b):
  if p+12>len(b):raise ValueError('chunk EOF')
  n=struct.unpack('>I',b[p:p+4])[0];t=b[p+4:p+8];end=p+12+n
  if end>len(b)or not all(65<=c<=90 or 97<=c<=122 for c in t)or t[2]&32:raise ValueError('chunk length/type')
  data=b[p+8:p+8+n];crc=struct.unpack('>I',b[p+8+n:end])[0]
  if zlib.crc32(t+data)&0xffffffff!=crc:raise ValueError('CRC')
  if t==b'IHDR':
   if names or n!=13:raise ValueError('IHDRorder')
   w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',data)
   if not(0<w<=2048 and 0<h<=2048)or [depth,color,comp,filt,inter]!=[8,2,0,0,0]:raise ValueError('IHDRvalues')
   dimensions=[w,h]
  elif t==b'IDAT':
   if dimensions is None or ended:raise ValueError('IDATorder')
   seen=True
  elif t==b'IEND':
   if n or not seen or end!=len(b):raise ValueError('IEND')
  elif t==b'PLTE':
   if dimensions is None or seen or b'PLTE'in names or n==0 or n%3 or n>768:raise ValueError('PLTE')
  elif t in [b'tRNS',b'acTL',b'fcTL',b'fdAT']:raise ValueError('Opacity or animation profile')
  elif not t[0]&32:raise ValueError('unknowncritical')
  if seen and t!=b'IDAT':ended=True
  names.append(t);p=end
 if not names or names[-1]!=b'IEND':raise ValueError('missingIEND')
 return dict(bytes=len(b),SHA256=hashlib.sha256(b).hexdigest(),dimensions=dimensions)
