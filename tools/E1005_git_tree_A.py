import hashlib
MODES={'040000':b'40000','100644':b'100644','100755':b'100755','120000':b'120000','160000':b'160000'}
def verify(frame):
 if frame['provider_truncated']:raise ValueError('logical tree truncated')
 nodes=frame['all_nodes'];groups={'':[]};expected={'':frame['root_tree_reported_SHA1']}
 for row in nodes:
  if row['type']=='tree':groups[row['path']]=[];expected[row['path']]=row['reported_SHA1']
 for row in nodes:
  path=row['path'];parent=path.rsplit('/',1)[0]if'/'in path else'';groups[parent].append(row)
 payloads={};certificates=[]
 for directory in sorted(groups,key=lambda s:s.encode('utf8')):
  entries=groups[directory]
  def order(row):return row['path'].rsplit('/',1)[-1].encode('utf8')+(b'/'if row['type']=='tree'else b'')
  parts=[]
  for row in sorted(entries,key=order):
   name=row['path'].rsplit('/',1)[-1].encode('utf8');parts.append(MODES[row['mode']]+b' '+name+bytes([0])+bytes.fromhex(row['reported_SHA1']))
  body=b''.join(parts);digest=hashlib.sha1(b'tree '+str(len(body)).encode('ascii')+bytes([0])+body).hexdigest();payloads[directory]=body
  certificates.append(dict(path=directory,reported_SHA1=expected[directory],computed_SHA1=digest,direct_children=len(entries),payload_bytes=len(body),payload_SHA256=hashlib.sha256(body).hexdigest(),matches=digest==expected[directory]))
 return certificates,payloads['']
