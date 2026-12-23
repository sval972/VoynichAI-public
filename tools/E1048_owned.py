import copy
from tools import E1048_io as io
from tools.E1039_writer import Writer
def records(counts,writers=1,labels=2):
 assert len(counts)==writers*labels*2;out=[]
 for w in range(writers):
  for c in range(labels):
   for rep in [1,2]:
    i=len(out);g=counts[i];character=chr(65+c);out.append(dict(ordinal=i,header=dict(character=character,codepoint=ord(character),UTF8_hex=character.encode().hex(),role='trn',site='UJI',writer_number=w,repetition=rep),stroke_count=g,stroke_count_lexeme=str(g),strokes=[dict(point_count=1,points=[[0,0,'0','0',0,1,2,3]])for _ in range(g)]))
 return out
def bind(root,source=None,counts=(1,1,2,2),writers=1,labels=2):
 io.local(root).mkdir(parents=True,exist_ok=False);p=copy.deepcopy(io.read(io.SPEC));p.update(expected_records=writers*labels*2,expected_writers=writers,expected_labels=labels,TRAIN_writer_declaration=[dict(writer_number=w,site='UJI')for w in range(writers)])
 source=records(counts,writers,labels)if source is None else source;p['inputs']={}
 for role in ['A','B']:
  path=root+'/'+role+'_owned.jsonl.gz';writer=Writer(path,p['container_limits'])
  for r in source:writer.add(r)
  receipt=writer.receipt();rp=root+'/'+role+'_receipt.json';io.write(rp,receipt);p['inputs'][role]=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp),rows=p['expected_records'],decoded_SHA256=receipt['decoded_SHA256'])
 return p
