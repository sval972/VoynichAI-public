import gzip,zlib,hashlib,json
from tools import E1014_io as io
from tools.E1000_frame_A import parse
from tools.E1005_tree_frame_A import normalize
def query(d,root,expected_rows=None):
 assert io.local(d['receipt']).stat().st_size<=4096
 assert io.sha(d['path'])==d['path_SHA256'] and io.sha(d['receipt'])==d['receipt_SHA256'];r=io.read(d['receipt']);compressed=io.local(d['path']).read_bytes();assert len(compressed)<=4*2**20 and r['status']=='COMPLETE' and type(r['rows'])is int and 0<=r['rows']<=4096 and r['compressed_bytes']==len(compressed) and r['compressed_SHA256']==d['path_SHA256'] and type(r['decoded_bytes'])is int and 0<=r['decoded_bytes']<=4*2**20
 assert set(r)==set('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split()) and type(r['compressed_bytes'])is int
 # Single-member framing gate supplements gzip's concatenating convenience API.
 decoder=zlib.decompressobj(31);guard=decoder.decompress(compressed,4*2**20+1);assert decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data and len(guard)<=4*2**20
 plain=bytearray()
 with gzip.open(io.local(d['path']),'rb') as f:
  while True:
   b=f.read(4096)
   if not b:break
   plain.extend(b);assert len(plain)<=4*2**20
 assert bytes(plain)==guard and len(plain)==r['decoded_bytes'] and hashlib.sha256(plain).hexdigest()==r['decoded_SHA256'];lines=bytes(plain).splitlines(keepends=True);assert len(lines)==r['rows'] and (expected_rows is None or len(lines)==expected_rows);nodes=[];api=[]
 for i,line in enumerate(lines):
  x=parse(line);assert set(x)==set('index field_presence path mode type reported_SHA1 size_present reported_size reported_URL'.split()) and type(x['index'])is int and x['index']==i and type(x['size_present'])is bool and io.canonical(x)==line
  row=dict(path=x['path'],mode=x['mode'],type=x['type'],sha=x['reported_SHA1'],url=x['reported_URL'])
  if x['size_present']:row['size']=x['reported_size']
  else:assert x['reported_size'] is None
  assert x['field_presence']==sorted(row);api.append(row);nodes.append(x)
 frame=normalize(json.dumps(dict(sha=root,url='https://api.github.com/repos/brendenlake/omniglot/git/trees/'+root,tree=api,truncated=False),ensure_ascii=True).encode('ascii'));assert frame['all_nodes']==nodes
 classes=[];matches=[]
 for x in nodes:
  basename=x['path'].rsplit('/',1)[-1];match=basename.endswith('.py') and 'stroke' in basename;classes.append(dict(index=x['index'],match=match))
  if match:matches.append({k:x[k] for k in ['index','path','mode','type','reported_SHA1','size_present','reported_size','reported_URL']})
 if len(matches)>20:primary=None;visible=None
 else:
  visible=matches;primary=len(matches)==1 and matches[0]['type']=='blob' and matches[0]['mode'] in ['100644','100755'] and matches[0]['size_present'] and matches[0]['reported_size']>0
 assert io.sha(d['path'])==d['path_SHA256'] and io.sha(d['receipt'])==d['receipt_SHA256']
 return dict(primary=primary,node_count=len(nodes),match_count=len(matches),matches=visible),classes
