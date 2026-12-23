import copy,hashlib
from tools import E1050_io as io
from tools.E1039_writer import Writer
def records(counts,writers=1,labels=2):
 assert len(counts)==writers*labels*2;out=[]
 for w in range(writers):
  for c in range(labels):
   for rep in [1,2]:
    i=len(out);out.append(dict(ordinal=i,source_record_SHA256=hashlib.sha256(('OWNED'+str(i)).encode()).hexdigest(),codepoint=65+c,site='UJI',writer=w,repetition=rep,groups=counts[i]))
 return out
def bind(root,source=None,counts=(1,1,2,2),writers=1,labels=2):
 io.local(root).mkdir(parents=True,exist_ok=False);p=copy.deepcopy(io.read(io.SPEC));p.update(expected_records=writers*labels*2,expected_writers=writers,expected_labels=labels,TRAIN_writer_declaration=[dict(writer_number=w,site='UJI')for w in range(writers)])
 source=records(counts,writers,labels)if source is None else source;p['inputs']={}
 for role in ['A','B']:
  path=root+'/'+role+'_owned.jsonl.gz';writer=Writer(path,p['container_limits'])
  for r in source:writer.add(r)
  rec=writer.receipt();rp=root+'/'+role+'_receipt.json';io.write(rp,rec);p['inputs'][role]=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp),rows=p['expected_records'],decoded_SHA256=rec['decoded_SHA256'])
 return p
