import hashlib
from functools import cmp_to_key
def verify(frame):
 if frame['provider_truncated']is not False:raise ValueError('incomplete recursive inventory')
 rows=frame['all_nodes'];directories=['']+[r['path']for r in rows if r['type']=='tree'];expected={r['path']:r['reported_SHA1']for r in rows if r['type']=='tree'};expected['']=frame['root_tree_reported_SHA1'];certs=[];root_body=None
 def base(row):return row['path'][row['path'].rfind('/')+1:].encode('utf-8')
 def compare(left,right):
  a=base(left);b=base(right);i=0
  while i<len(a)and i<len(b)and a[i]==b[i]:i+=1
  ca=a[i]if i<len(a)else(47 if left['type']=='tree'else 0);cb=b[i]if i<len(b)else(47 if right['type']=='tree'else 0)
  return(ca>cb)-(ca<cb)
 for directory in sorted(directories,key=lambda s:s.encode('utf-8')):
  children=[]
  for row in rows:
   pos=row['path'].rfind('/');parent=row['path'][:pos]if pos>=0 else''
   if parent==directory:children.append(row)
  children.sort(key=cmp_to_key(compare));buffer=bytearray()
  for row in children:
   mode=format(int(row['mode'],8),'o').encode('ascii');buffer.extend(mode);buffer.append(32);buffer.extend(base(row));buffer.append(0);buffer.extend(bytes.fromhex(row['reported_SHA1']))
  payload=bytes(buffer);h=hashlib.new('sha1');h.update(b'tree ');h.update(str(len(payload)).encode('ascii'));h.update(bytes((0,)));h.update(payload);actual=h.hexdigest()
  certs.append(dict(path=directory,reported_SHA1=expected[directory],computed_SHA1=actual,direct_children=len(children),payload_bytes=len(payload),payload_SHA256=hashlib.sha256(payload).hexdigest(),matches=actual==expected[directory]))
  if directory=='':root_body=payload
 assert root_body is not None
 return certs,root_body
