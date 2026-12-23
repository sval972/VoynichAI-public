import struct,binascii,hashlib,re
class Invalid(ValueError):pass
class Unsupported(ValueError):pass
def inspect(raw):
 rows=[];header=None
 try:
  if type(raw)is not bytes or len(raw)>65536:raise Unsupported()
  if raw[:8]!=b'\x89PNG\r\n\x1a\n':raise Invalid()
  cursor=8;seen_header=False;palette=False;idat=0;phase=0;done=False
  while cursor<len(raw):
   start=cursor
   if cursor+12>len(raw):raise Invalid()
   n=struct.unpack_from('>I',raw,cursor)[0];kind=raw[cursor+4:cursor+8];stop=cursor+12+n
   if stop>len(raw)or re.fullmatch(b'[A-Za-z]{4}',kind)is None or not 65<=kind[2]<=90:raise Invalid()
   data=raw[cursor+8:cursor+8+n];reported=struct.unpack_from('>I',raw,cursor+8+n)[0];computed=binascii.crc32(kind+data)
   if reported!=computed:raise Invalid()
   rows.append(dict(index=len(rows),offset=start,type=kind.decode('ascii'),bytes=n,data_SHA256=hashlib.sha256(data).hexdigest(),reported_CRC32=reported,computed_CRC32=computed));cursor=stop
   if not seen_header and kind!=b'IHDR':raise Invalid()
   if kind==b'IHDR':
    if seen_header or n!=13:raise Invalid()
    w,h,bits,color,compression,filtering,interlace=struct.unpack('>IIBBBBB',data);header=dict(width=w,height=h,bit_depth=bits,color_type=color,compression=compression,filter=filtering,interlace=interlace);seen_header=True
    if w==0 or h==0:raise Invalid()
    if max(w,h)>4096:raise Unsupported()
    allowed={0:[1,2,4,8,16],2:[8,16],3:[1,2,4,8],4:[8,16],6:[8,16]}
    if color not in allowed or bits not in allowed[color]or compression!=0 or filtering!=0 or interlace not in [0,1]:raise Invalid()
   elif kind==b'PLTE':
    if palette or phase or n==0 or n%3 or n>768 or header['color_type']in [0,4]or header['color_type']==3 and n//3>2**header['bit_depth']:raise Invalid()
    palette=True
   elif kind==b'IDAT':
    if phase==2 or header['color_type']==3 and not palette:raise Invalid()
    phase=1;idat+=1
   elif kind==b'IEND':
    if n or not idat or cursor!=len(raw):raise Invalid()
    done=True;break
   else:
    if 65<=kind[0]<=90:raise Unsupported()
    if phase==1:phase=2
  if not done:raise Invalid()
  status='COMPLETE_PNG_STRUCTURE_ONLY';condition=True
 except Invalid:status='INVALID_PNG_STRUCTURE';condition=False
 except Unsupported:status='UNSUPPORTED_OR_BOUNDED_PNG';condition=None
 return dict(status=status,prediction_pass=condition,IHDR=header,chunk_count=len(rows),chunks=rows,no_IDAT_or_pixel_decode=True)
