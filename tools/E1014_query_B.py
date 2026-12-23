import zlib,hashlib,json
from tools import E1014_io as io
from tools.E1000_frame_B import decode
from tools.E1005_tree_frame_B import normalize
def query(d,root,expected_rows=None):
 before=[io.sha(d[p]) for p in ['path','receipt']]
 if before!=[d['path_SHA256'],d['receipt_SHA256']]:raise ValueError('input identity')
 rb=io.local(d['receipt']).read_bytes()
 if len(rb)>4096:raise ValueError('receipt cap')
 receipt=decode(rb);body=io.local(d['path']).read_bytes()
 if set(receipt)!=set('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split()) or type(receipt['compressed_bytes'])!=int:raise ValueError('receipt fields')
 if len(body)>4194304 or receipt['status']!='COMPLETE' or type(receipt['rows'])!=int or receipt['rows']<0 or receipt['rows']>4096 or receipt['compressed_bytes']!=len(body) or receipt['compressed_SHA256']!=before[0] or type(receipt['decoded_bytes'])!=int or receipt['decoded_bytes']<0 or receipt['decoded_bytes']>4194304:raise ValueError('receipt')
 engine=zlib.decompressobj(wbits=31);plain=engine.decompress(body,4194305)
 if not engine.eof or engine.unused_data or engine.unconsumed_tail or len(plain)>4194304 or len(plain)!=receipt['decoded_bytes'] or hashlib.sha256(plain).hexdigest()!=receipt['decoded_SHA256']:raise ValueError('whole gzip frame')
 lines=plain.splitlines(keepends=True)
 if len(lines)!=receipt['rows'] or expected_rows is not None and len(lines)!=expected_rows:raise ValueError('row count')
 nodes=[];reconstructed=[]
 for index,line in enumerate(lines):
  x=decode(line)
  if type(x)!=dict or sorted(x)!=sorted(['index','field_presence','path','mode','type','reported_SHA1','size_present','reported_size','reported_URL']) or type(x['index'])!=int or x['index']!=index or type(x['size_present'])!=bool or io.canonical(x)!=line:raise ValueError('node frame')
  node={'path':x['path'],'mode':x['mode'],'type':x['type'],'sha':x['reported_SHA1'],'url':x['reported_URL']}
  if x['size_present'] is True:node['size']=x['reported_size']
  elif x['reported_size'] is not None:raise ValueError('absent size')
  if sorted(node)!=x['field_presence']:raise ValueError('field presence')
  nodes.append(x);reconstructed.append(node)
 api=dict(sha=root,url='https://api.github.com/repos/brendenlake/omniglot/git/trees/'+root,tree=reconstructed,truncated=False)
 if normalize(json.dumps(api,ensure_ascii=True).encode('ascii'))['all_nodes']!=nodes:raise ValueError('original schema')
 classifications=[];selected=[]
 for node in nodes:
  name=node['path'][node['path'].rfind('/')+1:];chosen=len(name)>=3 and name[-3:]=='.py' and name.find('stroke')>=0;classifications.append(dict(index=node['index'],match=chosen))
  if chosen:selected.append(dict(index=node['index'],path=node['path'],mode=node['mode'],type=node['type'],reported_SHA1=node['reported_SHA1'],size_present=node['size_present'],reported_size=node['reported_size'],reported_URL=node['reported_URL']))
 prediction=None
 if len(selected)<=20:
  prediction=False
  if len(selected)==1:
   item=selected[0];prediction=item['type']=='blob' and item['mode'] in ('100644','100755') and item['size_present'] is True and item['reported_size']>0
 if [io.sha(d[p]) for p in ['path','receipt']]!=before:raise ValueError('source changed')
 return dict(primary=prediction,node_count=len(nodes),match_count=len(selected),matches=selected if len(selected)<=20 else None),classifications
