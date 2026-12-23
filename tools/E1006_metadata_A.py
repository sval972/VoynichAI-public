import re,base64,hashlib
from tools import E1006_io as io
from tools.E1006_packet_A import packet
def normalize(x,s):
 if type(x)is not dict:raise ValueError('object')
 name=x['name'];n=x['size'];h=x['sha']
 if type(name)is not str or re.fullmatch('[A-Za-z0-9_.-]{1,128}',name)is None or name in ['.','..']or x['path']!=name or x['type']!='file':raise ValueError('root ordinary filename')
 if type(n)is not int or not 0<=n<=16384 or type(h)is not str or re.fullmatch('[0-9a-f]{40}',h)is None:raise ValueError('size/hash')
 if x['git_url']!=s['git_prefix']+'blobs/'+h or x['url']!=s['contents_prefix']+name+'?ref='+s['commit']or x['encoding']!='base64'or type(x['content'])is not str:raise ValueError('identity URLs/encoding')
 compact=''.join(c for c in x['content']if c not in ' \t\r\n');raw=base64.b64decode(compact.encode('ascii'),validate=True)
 if base64.b64encode(raw).decode('ascii')!=compact or len(raw)!=n:raise ValueError('canonical base64 and length')
 got=hashlib.sha1(b'blob '+str(len(raw)).encode('ascii')+b'\0'+raw).hexdigest()
 if got!=h:raise ValueError('Git blob identity')
 text=raw.decode('utf8')
 if '\0'in text or len(text)>4096:raise ValueError('document cap/NUL')
 crlf=text.count('\r\n')
 return dict(reported_name=name,reported_path=x['path'],reported_blob_SHA1=h,reported_URL=x['url'],reported_git_URL=x['git_url'],reported_size=n,decoded_bytes=len(raw),decoded_SHA256=hashlib.sha256(raw).hexdigest(),Git_blob_ID_verified=True,ASCII_base64_whitespace_removed=len(x['content'])-len(compact),UTF8_document=text,document_scalars=len(text),document_BOM_present=text.startswith('\ufeff'),raw_line_endings=dict(CRLF=crlf,LF=text.count('\n')-crlf,CR=text.count('\r')-crlf),document_bytes_and_whitespace_preserved=True)
def project(paths):
 if type(paths)is not list or len(paths)!=1:raise ValueError('singleton')
 before={p:io.sha(p)for p in paths};x,frame=packet(paths[0],0);d=None
 if frame['source_status']=='COMPLETE_ENTITY':d=normalize(x,io.read(io.SOURCE))
 for p,h in before.items():
  if io.sha(p)!=h:raise ValueError('source changed')
 return dict(source_frames=[frame],document=d,prediction_pass=None if d is None else bool(d['document_scalars']),one_semantic_observer_not_two_legal_witnesses=True,no_all_file_rights_or_native_admission=True)
