import copy
from tools import E1045_io as io
from tools.E1039_writer import Writer
from tools.E1042_construct import construct,serialize

def fixtures(kind='positive'):
 result=[]
 for writer in [1,2]:
  for character in ['A','B']:
   for rep in [1,2]:
    shape=[[(0,0),(2,0)],[(1,0)]]if character=='A'or kind=='ambiguous'else[[(0,0),(0,2)],[(0,1)]]
    if kind=='unsupported':shape=[[(0,0)],[(0,0)]]
    shift=writer*5+rep;groups=[[(x+shift,y-shift)for x,y in g]for g in shape];header=dict(character=character,codepoint=ord(character),UTF8_hex=character.encode().hex(),role='trn',site='UJI',writer_number=writer,repetition=rep)
    if kind!='same_writer'or writer==1:result.append((header,groups))
 return result

def row(ordinal,header,groups):return dict(ordinal=ordinal,header=header,stroke_count=len(groups),strokes=[dict(point_count=len(g),points=[[x,y,str(x),str(y),0,0,0,0]for x,y in g])for g in groups])

def bind(root,kind='positive',cell_cap=None,distance_cap=None):
 io.local(root).mkdir(parents=True,exist_ok=False);p=copy.deepcopy(io.read(io.SPEC));source=fixtures(kind);p['expected_records']=len(source);p['inputs']={};p['generated_controls']={}
 if cell_cap is not None:p['logical_cell_cap']=cell_cap
 if distance_cap is not None:p['logical_distance_cap']=distance_cap
 for role in ['A','B']:
  path=root+'/'+role+'_input.jsonl.gz';w=Writer(path,p['container_limits'])
  for i,(h,g)in enumerate(source):w.add(row(i,h,g))
  r=w.receipt();rp=root+'/'+role+'_input_receipt.json';io.write(rp,r);p['inputs'][role]=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp),rows=len(source),decoded_SHA256=r['decoded_SHA256'])
  h,g=source[0];witness=[0,1,0,0]if kind=='unsupported'else[1,0,0,0];c=construct(g,witness);raw=serialize(h,c['generated_groups']);path=root+'/'+role+'_generated_control.txt';io.local(path).open('xb').write(raw);p['generated_controls'][role]=dict(path=path,SHA256=io.sha(path),bytes=len(raw))
 return p
