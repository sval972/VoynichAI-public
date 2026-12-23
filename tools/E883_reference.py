import hashlib,zlib,json,struct,math
def byte_map():
 direct=list(range(33,127))+list(range(161,173))+list(range(174,256));mapping={b:chr(b) for b in direct};missing=[b for b in range(256) if b not in mapping]
 for i,b in enumerate(missing):mapping[b]=chr(256+i)
 return mapping,direct+missing
def table(plain,consumed=48894):
 if type(consumed)is not int or not 0<=consumed<=48894 or len(plain)>2**23:raise ValueError('BPE table bound')
 text=plain.decode('utf8',errors='strict');rows=text.split('\n')
 if len(rows)>300000 or len(rows)<consumed+1 or max(map(len,rows),default=0)>1024 or any(0xD800<=ord(c)<=0xDFFF for c in text):raise ValueError('BPE rows/scalars')
 pairs=[];seen=set()
 for row in rows[1:consumed+1]:
  parts=row.split()
  if len(parts)!=2 or tuple(parts)in seen:raise ValueError('BPE pair schema/duplicate')
  pairs.append(tuple(parts));seen.add(tuple(parts))
 mapping,order=byte_map();seed=[mapping[b] for b in order];vocab=seed+[s+'</w>' for s in seed]+[a+b for a,b in pairs]+['<start_of_text>','<end_of_text>']
 if len(vocab)!=514+consumed or len(set(vocab))!=len(vocab):raise ValueError('BPE vocabulary collision')
 return dict(mapping=mapping,encoder={word:i for i,word in enumerate(vocab)},ranks={pair:i for i,pair in enumerate(pairs)},BOS=512+consumed,EOS=513+consumed,vocab_size=len(vocab))
def asset_table(raw,expected_gzip_SHA256,expected_plain_SHA256):
 if len(raw)>2**21 or hashlib.sha256(raw).hexdigest()!=expected_gzip_SHA256:raise ValueError('BPE compressed identity')
 d=zlib.decompressobj(16+zlib.MAX_WBITS);plain=d.decompress(raw,2**23+1)
 if len(plain)>2**23 or not d.eof or d.unused_data or d.unconsumed_tail or hashlib.sha256(plain).hexdigest()!=expected_plain_SHA256:raise ValueError('one bounded BPE gzip/plain identity')
 result=table(plain);assert result['vocab_size']==49408 and result['BOS']==49406 and result['EOS']==49407;return result
def lexer(value):
 if type(value)is not str or not value.isascii() or any(not ('a'<=c.lower()<='z' or c in '.- \t\n\r\v\f') for c in value):raise ValueError('restricted ASCII fixture only')
 out=[];i=0;value=value.lower()
 while i<len(value):
  if value[i]in ' \t\n\r\v\f':i+=1;continue
  j=i+1;letters='a'<=value[i]<='z'
  while j<len(value) and (('a'<=value[j]<='z') if letters else value[j]in '.-'):j+=1
  out.append(value[i:j]);i=j
 return out
def merge_word(word,ranks):
 if not word:return []
 pieces=list(word);pieces[-1]+='</w>'
 while len(pieces)>1:
  candidates=[(ranks[(pieces[i],pieces[i+1])],(pieces[i],pieces[i+1])) for i in range(len(pieces)-1) if (pieces[i],pieces[i+1])in ranks]
  if not candidates:break
  pair=min(candidates,key=lambda x:x[0])[1];result=[];i=0
  while i<len(pieces):
   if i+1<len(pieces) and (pieces[i],pieces[i+1])==pair:result.append(pieces[i]+pieces[i+1]);i+=2
   else:result.append(pieces[i]);i+=1
  pieces=result
 return pieces
def encode(strings,definition,context=77):
 if type(context)is not int or context<2:raise ValueError('context needs BOS/EOS')
 result=[]
 for value in strings:
  ids=[definition['BOS']]
  for word in lexer(value):
   transformed=''.join(definition['mapping'][b] for b in word.encode('utf8'));ids.extend(definition['encoder'][piece] for piece in merge_word(transformed,definition['ranks']))
  ids.append(definition['EOS'])
  if len(ids)>context:ids=ids[:context];ids[-1]=definition['EOS']
  result.append(ids+[0]*(context-len(ids)))
 return result
def strict_json(raw):
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError('duplicate JSON key')
   d[k]=v
  return d
 value=json.loads(raw.decode('utf8',errors='strict'),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
 def scalar(v):
  if type(v)is float and not math.isfinite(v):raise ValueError('nonfinite JSON number')
  if isinstance(v,str) and any(0xD800<=ord(c)<=0xDFFF for c in v):raise ValueError('non scalar JSON')
  if isinstance(v,list):
   for x in v:scalar(x)
  if isinstance(v,dict):
   for k,x in v.items():scalar(k);scalar(x)
 scalar(value);return value
def safetensors(raw,expected):
 if len(raw)>8192 or len(raw)<10:raise ValueError('synthetic safetensors size')
 n=struct.unpack('<Q',raw[:8])[0]
 if not 2<=n<=4096 or n%8 or 8+n>len(raw) or raw[8:9]!=b'{':raise ValueError('bounded aligned JSON header')
 h=strict_json(raw[8:8+n]);key=expected['key']
 if type(h)is not dict or set(h)!={key,'__metadata__'} or h['__metadata__']!=expected['metadata']:raise ValueError('exact synthetic key/metadata')
 info=h[key]
 if type(info)is not dict or set(info)!={'dtype','shape','data_offsets'} or info['dtype']!='F32':raise ValueError('F32 tensor header')
 if type(info['shape'])is not list or any(type(i)is not int for i in info['shape']) or info['shape']!=[2,3]:raise ValueError('exact matrix shape')
 if type(info['data_offsets'])is not list or any(type(i)is not int for i in info['data_offsets']) or info['data_offsets']!=[0,24]:raise ValueError('exact payload offsets')
 values=[x for row in expected['values'] for x in row]
 if len(values)!=6 or any(type(x)not in [int,float] or not math.isfinite(x) for x in values):raise ValueError('fixed finite matrix')
 payload=raw[8+n:];wanted=struct.pack('<6f',*values)
 if len(payload)!=24 or payload!=wanted:raise ValueError('exact six float32 payload bytes')
 return dict(dtype='F32',shape=[2,3],values=[list(struct.unpack('<3f',payload[:12])),list(struct.unpack('<3f',payload[12:]))],metadata=h['__metadata__'],header_bytes=n,payload_bytes=24,total_bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),strict_bytes_pass=True)
