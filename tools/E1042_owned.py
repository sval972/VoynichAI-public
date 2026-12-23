import copy
from tools import E1042_io as io
from tools.E1039_writer import Writer
FIXTURES=[ [[(0,0),(2,2)],[(0,2),(2,0)]], [[(0,0)],[(2,2)]], [[(0,0),(0,0),(1,1)]], [[(0,0),(1,0)],[(1,0),(2,0)],[(2,0),(3,0)]] ]
def row(ordinal,groups):return dict(ordinal=ordinal,header=dict(character='A',codepoint=65,UTF8_hex='41',role='trn',site='UJI',writer_number=1,repetition=1),stroke_count=len(groups),strokes=[dict(point_count=len(g),points=[[x,y,str(x),str(y),0,0,0,0]for x,y in g])for g in groups])
def bind(root,fixtures=None,cap=None):
 io.local(root).mkdir(parents=True,exist_ok=False);p=copy.deepcopy(io.read(io.SPEC));fixtures=FIXTURES if fixtures is None else fixtures;data=[row(i,g)for i,g in enumerate(fixtures)];p['inputs']={};p['expected_records']=len(data)
 if cap is not None:p['logical_pair_cap']=cap
 for role in ['A','B']:
  path=root+'/'+role+'_input.jsonl.gz';w=Writer(path,p['container_limits'])
  for r in data:w.add(r)
  receipt=w.receipt();rp=root+'/'+role+'_input_receipt.json';io.write(rp,receipt);p['inputs'][role]=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp),rows=len(data),decoded_SHA256=receipt['decoded_SHA256'])
 return p
