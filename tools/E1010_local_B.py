import hashlib
def inspect(raw,row,central):
 if type(raw)!=bytes or len(raw)>41943040 or type(central)!=int or central<0 or central>len(raw):raise ValueError('binary frame')
 offset=row['reported_local_header_offset'];original=bytes.fromhex(row['original_name_hex'])
 if type(offset)!=int or offset<0 or offset+30>central:raise ValueError('local offset')
 head=raw[offset:offset+30]
 if head[:4]!=bytes([80,75,3,4]):raise ValueError('local magic')
 def num(a,b):return int.from_bytes(head[a:b],'little')
 version=num(4,6);flags=num(6,8);method=num(8,10);time=num(10,12);date=num(12,14);crc=num(14,18);csize=num(18,22);usize=num(22,26);nlen=num(26,28);xlen=num(28,30)
 if flags not in (0,8,2048,2056)or flags!=row['flags']or method not in (0,8)or method!=row['compression_method']or version!=row['extract_version']+256*row['reserved']:raise ValueError('local source metadata')
 year,month,day,hour,minute,second=row['DOS_derived_date_time']
 if time!=hour*2048+minute*32+second//2 or date!=(year-1980)*512+month*32+day:raise ValueError('local DOS fields')
 begin=offset+30+nlen+xlen
 if nlen!=len(original)or begin>central or raw[offset+30:offset+30+nlen]!=original:raise ValueError('local name/length')
 extra=raw[offset+30+nlen:begin];types=[];cursor=0
 while cursor<len(extra):
  if len(extra)-cursor<4:raise ValueError('extra fixed header')
  kind=int.from_bytes(extra[cursor:cursor+2],'little');n=int.from_bytes(extra[cursor+2:cursor+4],'little');cursor+=4
  if kind in (1,28789)or cursor+n>len(extra):raise ValueError('extra data/override')
  types.append(kind);cursor+=n
 wanted=(row['reported_CRC32'],row['reported_compressed_bytes'],row['reported_uncompressed_bytes']);actual=(crc,csize,usize)
 if flags&8:
  for x,y in zip(actual,wanted):
   if x!=0 and x!=y:raise ValueError('descriptor local mismatch')
 elif actual!=wanted:raise ValueError('declared local sizes/CRC')
 stop=begin+wanted[1]
 if stop>central:raise ValueError('payload beyond directory')
 descriptor=b''
 if flags&8:
  alternatives=[]
  for prefix in [0,4]:
   length=prefix+12
   if stop+length>central:continue
   part=raw[stop:stop+length]
   if prefix and part[:4]!=bytes([80,75,7,8]):continue
   values=tuple(int.from_bytes(part[prefix+4*i:prefix+4*i+4],'little')for i in range(3))
   if values==wanted:alternatives.append(part)
  if len(alternatives)!=1:raise ValueError('descriptor interpretations')
  descriptor=alternatives[0]
 return dict(local_header_offset=offset,payload_offset=begin,compressed_end=stop,local_extra_bytes=xlen,local_extra_SHA256=hashlib.sha256(extra).hexdigest(),local_extra_types=types,data_descriptor_bytes=len(descriptor),data_descriptor_SHA256=hashlib.sha256(descriptor).hexdigest(),raw_local_name_verified=True,local_central_selected_fields_verified=True)
