import hashlib
def base64manual(s):
 if type(s)!=str or len(s)%4:raise ValueError('base64type/length')
 alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';table={c:i for i,c in enumerate(alphabet)}
 padding=2 if s.endswith('==')else 1 if s.endswith('=')else 0;n=len(s)//4*3-padding
 if n<0 or n>2097152:raise ValueError('payload cap')
 output=bytearray()
 for start in range(0,len(s),4):
  part=s[start:start+4];last=start+4==len(s)
  if part[0]not in table or part[1]not in table:raise ValueError('alphabet')
  a=table[part[0]];b=table[part[1]]
  if part[2]=='=':
   if not last or part[3]!='='or b%16:raise ValueError('padding')
   c=d=0
  else:
   if part[2]not in table:raise ValueError('alphabet')
   c=table[part[2]]
   if part[3]=='=':
    if not last or c%4:raise ValueError('padding')
    d=0
   else:
    if part[3]not in table:raise ValueError('alphabet')
    d=table[part[3]]
  word=a*262144+b*4096+c*64+d
  output.extend([(word>>16)&255,(word>>8)&255,word&255])
 return bytes(output[:n])
CRC=[]
for i in range(256):
 v=i
 for _ in range(8):v=(v>>1)^0xedb88320 if v&1 else v>>1
 CRC.append(v)
def crc(data):
 v=0xffffffff
 for b in data:v=CRC[(v^b)&255]^(v>>8)
 return v^0xffffffff
def pngscan(raw):
 if len(raw)>2097152 or raw[:8]!=bytes([137,80,78,71,13,10,26,10]):raise ValueError('PNG')
 at=8;types=[];size=None;had=False;closed=False
 while at<len(raw):
  if at+12>len(raw):raise ValueError('chunkheader')
  count=int.from_bytes(raw[at:at+4],'big');name=raw[at+4:at+8];after=at+count+12
  if after>len(raw)or len(name)!=4 or any(not(65<=x<=90 or 97<=x<=122)for x in name)or not 65<=name[2]<=90:raise ValueError('extent/type')
  body=raw[at+8:at+8+count]
  if crc(name+body)!=int.from_bytes(raw[at+8+count:after],'big'):raise ValueError('CRC')
  if name==b'IHDR':
   if types or count!=13:raise ValueError('firstheader')
   w=int.from_bytes(body[:4],'big');h=int.from_bytes(body[4:8],'big')
   if w<1 or w>2048 or h<1 or h>2048 or list(body[8:])!=[8,2,0,0,0]:raise ValueError('IHDRvalues')
   size=[w,h]
  elif name==b'IDAT':
   if size is None or closed:raise ValueError('IDATorder')
   had=True
  elif name==b'IEND':
   if count!=0 or had is False or after!=len(raw):raise ValueError('end')
  elif name==b'PLTE':
   if size is None or had or types.count(b'PLTE')!=0 or count==0 or count%3!=0 or count>768:raise ValueError('palette')
  elif name in (b'tRNS',b'acTL',b'fcTL',b'fdAT'):raise ValueError('Opaque single frame required')
  elif name[0]&32==0:raise ValueError('critical')
  if had and name!=b'IDAT':closed=True
  types.append(name);at=after
 if len(types)==0 or types[-1]!=b'IEND':raise ValueError('missingend')
 return dict(bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),dimensions=size)
