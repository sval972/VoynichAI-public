import json,hashlib
from tools import E1014_io as io
from tools.E1005_tree_frame_A import normalize
from tools.E991_ledger_io import Writer
ROOT='a'*40;API='https://api.github.com/repos/brendenlake/omniglot/git/'
def node(path,size=1,mode='100644',kind='blob'):
 h=hashlib.sha1(path.encode('utf8')).hexdigest();r=dict(path=path,mode=mode,type=kind,sha=h,url=API+{'blob':'blobs','tree':'trees','commit':'commits'}[kind]+'/'+h)
 if kind=='blob':r['size']=size
 return r
def nodes_to_rows(nodes):return normalize(json.dumps(dict(sha=ROOT,url=API+'trees/'+ROOT,tree=nodes,truncated=False),ensure_ascii=True).encode('ascii'))['all_nodes']
def fixture(root,rows):
 io.local(root).mkdir(parents=True,exist_ok=False);path=root+'/nodes.jsonl.gz';w=Writer(io.local(path),4*2**20)
 for row in rows:w.add(row)
 receipt=root+'/receipt.json';io.write(receipt,w.receipt());return dict(path=path,receipt=receipt,path_SHA256=io.sha(path),receipt_SHA256=io.sha(receipt))
