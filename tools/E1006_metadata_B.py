import hashlib
from tools import E1006_io as io
from tools.E1006_packet_B import packet
def normalize(v,s):
 if type(v)!=dict:raise ValueError('root')
 name=v['name'];size=v['size'];oid=v['sha'];chars='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_.-'
 if type(name)!=str or not 1<=len(name)<=128 or any(c not in chars for c in name)or name in ('.','..')or v['path']!=name or v['type']!='file':raise ValueError('filename/type')
 if type(size)!=int or size<0 or size>16384 or type(oid)!=str or len(oid)!=40 or any(c not in '0123456789abcdef'for c in oid):raise ValueError('length/oid')
 if v['encoding']!='base64'or type(v['content'])!=str or v['url']!=s['contents_prefix']+name+'?ref='+s['commit']or v['git_url']!=s['git_prefix']+'blobs/'+oid:raise ValueError('document metadata')
 compact='';removed=0
 for c in v['content']:
  if c in (' ','\t','\r','\n'):removed+=1
  else:compact+=c
 if len(compact)%4:raise ValueError('base64 length')
 alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';out=bytearray()
 for pos in range(0,len(compact),4):
  q=compact[pos:pos+4];padding=0
  while padding<4 and q[3-padding]=='=':padding+=1
  if padding>2 or padding and pos+4!=len(compact):raise ValueError('padding')
  vals=[]
  for i,c in enumerate(q):
   if i>=4-padding:
    if c!='=':raise ValueError('padding position')
    vals.append(0)
   else:
    if c not in alphabet:raise ValueError('alphabet')
    vals.append(alphabet.index(c))
  if padding==2 and vals[1]%16 or padding==1 and vals[2]%4:raise ValueError('padding bits')
  n=vals[0]*262144+vals[1]*4096+vals[2]*64+vals[3];out.append(n//65536)
  if padding<2:out.append(n//256%256)
  if padding<1:out.append(n%256)
 raw=bytes(out)
 if len(raw)!=size or hashlib.sha1(('blob '+str(len(raw))).encode('ascii')+bytes([0])+raw).hexdigest()!=oid:raise ValueError('blob length/identity')
 text=raw.decode('utf8')
 if any(c=='\0'for c in text)or len(text)>4096:raise ValueError('document size/NUL')
 crlf=lf=cr=0;j=0
 while j<len(text):
  if text[j]=='\r':
   if j+1<len(text)and text[j+1]=='\n':crlf+=1;j+=2;continue
   cr+=1
  elif text[j]=='\n':lf+=1
  j+=1
 return dict(reported_name=name,reported_path=v['path'],reported_blob_SHA1=oid,reported_URL=v['url'],reported_git_URL=v['git_url'],reported_size=size,decoded_bytes=len(raw),decoded_SHA256=hashlib.sha256(raw).hexdigest(),Git_blob_ID_verified=True,ASCII_base64_whitespace_removed=removed,UTF8_document=text,document_scalars=len(text),document_BOM_present=text[:1]=='\ufeff',raw_line_endings=dict(CRLF=crlf,LF=lf,CR=cr),document_bytes_and_whitespace_preserved=True)
def project(paths):
 if type(paths)!=list or len(paths)!=1:raise ValueError('one packet')
 old=[io.sha(p)for p in paths];x,f=packet(paths[0],0);doc=None
 if f['source_status']=='COMPLETE_ENTITY':doc=normalize(x,io.read(io.SOURCE))
 if [io.sha(p)for p in paths]!=old:raise ValueError('changed input')
 return dict(source_frames=[f],document=doc,prediction_pass=None if doc is None else doc['document_scalars']>0,one_semantic_observer_not_two_legal_witnesses=True,no_all_file_rights_or_native_admission=True)
