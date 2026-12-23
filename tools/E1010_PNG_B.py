import hashlib,string
from tools.E1010_crc_B import crc32
def inspect(raw):
 entries=[];ihdr=None
 def invalid():raise ValueError('invalid')
 def bounded():raise NotImplementedError('unsupported')
 try:
  if type(raw)!=bytes or len(raw)>65536:bounded()
  if raw[0:8]!=bytes([137,80,78,71,13,10,26,10]):invalid()
  pos=8;first=True;has_palette=False;state=0;idats=0;finished=False
  while pos<len(raw):
   offset=pos
   if len(raw)-pos<12:invalid()
   length=int.from_bytes(raw[pos:pos+4],'big');kind=raw[pos+4:pos+8];end=pos+length+12
   if end>len(raw)or len(kind)!=4 or any(c not in b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'for c in kind)or kind[2]not in b'ABCDEFGHIJKLMNOPQRSTUVWXYZ':invalid()
   data=raw[pos+8:pos+8+length];reported=int.from_bytes(raw[pos+8+length:end],'big');actual=crc32(kind+data)
   if actual!=reported:invalid()
   entries.append(dict(index=len(entries),offset=offset,type=kind.decode('ascii'),bytes=length,data_SHA256=hashlib.sha256(data).hexdigest(),reported_CRC32=reported,computed_CRC32=actual));pos=end
   if first:
    if kind!=b'IHDR':invalid()
    first=False
   if kind==b'IHDR':
    if ihdr is not None or length!=13:invalid()
    w=int.from_bytes(data[:4],'big');h=int.from_bytes(data[4:8],'big');bits,color,comp,filt,inter=data[8:13];ihdr=dict(width=w,height=h,bit_depth=bits,color_type=color,compression=comp,filter=filt,interlace=inter)
    if not w or not h:invalid()
    if w>4096 or h>4096:bounded()
    if color==0:valid=bits in (1,2,4,8,16)
    elif color in (2,4,6):valid=bits in (8,16)
    elif color==3:valid=bits in (1,2,4,8)
    else:valid=False
    if not valid or comp or filt or inter not in (0,1):invalid()
   elif kind==b'PLTE':
    if has_palette or state!=0 or not length or length%3 or length>768 or ihdr['color_type']in (0,4):invalid()
    if ihdr['color_type']==3 and length//3>(1<<ihdr['bit_depth']):invalid()
    has_palette=True
   elif kind==b'IDAT':
    if state==2 or ihdr['color_type']==3 and not has_palette:invalid()
    state=1;idats+=1
   elif kind==b'IEND':
    if length!=0 or idats==0 or pos!=len(raw):invalid()
    finished=True;break
   else:
    if kind[0]&32==0:bounded()
    if state==1:state=2
  if not finished:invalid()
  status='COMPLETE_PNG_STRUCTURE_ONLY';condition=True
 except ValueError:status='INVALID_PNG_STRUCTURE';condition=False
 except NotImplementedError:status='UNSUPPORTED_OR_BOUNDED_PNG';condition=None
 return dict(status=status,prediction_pass=condition,IHDR=ihdr,chunk_count=len(entries),chunks=entries,no_IDAT_or_pixel_decode=True)
