import struct,binascii,zlib
def chunk(kind,body):return struct.pack('>I',len(body))+kind+body+struct.pack('>I',binascii.crc32(kind+body))
def container(width,height,data,*,depth=1,color=0,interlace=0,split=False,extra=b''):
 header=struct.pack('>IIBBBBB',width,height,depth,color,0,0,interlace);payload=zlib.compress(data,9);parts=[payload] if not split else [b'',payload[:1],payload[1:len(payload)//2],payload[len(payload)//2:],b'']
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+extra+b''.join(chunk(b'IDAT',p) for p in parts)+chunk(b'IEND',b'')
def make(width,height,kind=0,pattern=2,padding=1,split=False):
 pixels=bytes((0 if pattern==0 else 1 if pattern==1 else ((x*17+y*11+x*y)%13<6)) for y in range(height) for x in range(width));stride=(width+7)//8;rawrows=[];filtered=bytearray();previous=[0]*stride
 for y in range(height):
  row=[0]*stride
  for x in range(stride*8):
   bit=pixels[y*width+x] if x<width else padding
   row[x//8]|=bit<<(7-x%8)
  rawrows.extend(row);filtered.append(kind)
  for j,value in enumerate(row):
   a=row[j-1] if j else 0;b=previous[j];c=previous[j-1] if j else 0
   if kind==0:p=0
   elif kind==1:p=a
   elif kind==2:p=b
   elif kind==3:p=(a+b)//2
   else:
    target=a+b-c;p=min([a,b,c],key=lambda v:abs(target-v))
   filtered.append((value-p)%256)
  previous=row
 return container(width,height,bytes(filtered),split=split),pixels,bytes(rawrows),bytes(filtered)
