import copy,hashlib
from tools import E1046_io_v2 as io
from tools.E1039_writer import Writer
def fixture(kind='mixed'):
 if kind=='mixed':items=[(1,1,65,1,65),(1,1,66,1,65),(1,2,65,1,65),(1,2,65,2,65),(2,1,66,2,66),(2,2,67,1,67),(None,2,66,1,None)]
 elif kind=='cross_writer':items=[(1,1,65,1,65),(1,2,66,1,66)]
 elif kind=='unambiguous':items=[(1,1,65,1,65),(1,2,65,1,65),(2,1,66,1,66)]
 elif kind=='unsupported':items=[(None,1,65,1,None),(None,2,66,1,None)]
 elif kind=='empty':items=[]
 else:raise ValueError(kind)
 features=[];predictions=[];width=(len(items)+7)//8
 for i,(bits,writer,label,rep,pred)in enumerate(items):
  supported=bits is not None;features.append(dict(ordinal=i,source_record_SHA256=hashlib.sha256(('AUTHORED'+str(i)).encode()).hexdigest(),header=[label,'UJI',writer,rep],bits=None if bits is None else bits.to_bytes(32,'little').hex(),domain='SUPPORTED'if supported else'UNSUPPORTED_ZERO_EXTENT'));predictions.append(dict(ordinal=i,minimum_distance=0 if supported else None,minimum_mask_hex='00'*width,eligible_candidates=1 if supported else 0,recorded_prediction=pred,wrong_prediction=None,recorded_correct=pred==label,wrong_correct=False,abstention_reason=None if supported else'UNSUPPORTED_ZERO_EXTENT'))
 return features,predictions
def bind(root,kind='mixed',cap=None,transform=None):
 io.local(root).mkdir(parents=True,exist_ok=False);p=copy.deepcopy(io.read(io.SPEC));fs,ps=fixture(kind)
 if transform:transform(fs,ps)
 p.update(expected_records=len(fs),expected_supported=sum(f['bits']is not None for f in fs),expected_unsupported=sum(f['bits']is None for f in fs),expected_source_correct=sum(r['recorded_correct']for r in ps));p['inputs']={}
 if cap is not None:p['logical_membership_cap']=cap
 for role in ['A','B']:
  p['inputs'][role]={}
  for name,records in [('features',fs),('predictions',ps)]:
   path=root+'/'+role+'_'+name+'.jsonl.gz';w=Writer(path,p['container_limits'])
   for record in records:w.add(record)
   r=w.receipt();rp=root+'/'+role+'_'+name+'_receipt.json';io.write(rp,r);p['inputs'][role][name]=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp),rows=len(records),decoded_SHA256=r['decoded_SHA256'])
 return p
