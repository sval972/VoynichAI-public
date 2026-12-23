"""Tensor-only encoder input/output plumbing; no class labels or baselines."""
import hashlib,struct,sys
from pathlib import Path
def decode(mode,raw,torch,np):
 if sys.byteorder!='little'or len(raw)!=602112:raise ValueError('EXACT_LE_INPUT_BYTES')
 if mode=='producer':tensor=torch.from_numpy(np.frombuffer(raw,dtype='<f4').copy().reshape(3,224,224))
 elif mode=='reference':tensor=torch.tensor(struct.unpack('<150528f',raw),dtype=torch.float32,device='cpu').reshape(3,224,224)
 else:raise ValueError('ROLE')
 if tensor.dtype!=torch.float32 or str(tensor.device)!='cpu'or list(tensor.shape)!=[3,224,224]or not tensor.is_contiguous()or not bool(torch.isfinite(tensor).all()):raise ValueError('FIXED_INPUT_TENSOR')
 back=tensor.detach().numpy().astype('<f4',copy=False).tobytes()
 if back!=raw:raise ValueError('INPUT_ROUNDTRIP_BITS')
 return tensor
class OwnedStub:
 training=False
 def __init__(self,torch):self.torch=torch
 def encode_image(self,x,normalize=False):
  assert normalize is False and list(x.shape)==[1,3,224,224]
  return (self.torch.arange(1,513,dtype=self.torch.float32,device='cpu')*x[0,0,0,2]).reshape(1,512)
 def parameters(self):return iter(())
def execute(mode,model,items,torch,np,root,destination,stage):
 rows=[];checks=[]
 with torch.autocast('cpu',enabled=False),torch.inference_mode():
  for item in items:
   stage('INPUT_SLOT_'+str(item['slot']));p=Path(root,item['path']);raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest()
   if len(raw)!=item['bytes']or h!=item['SHA256']:raise ValueError('INPUT_IDENTITY')
   tensor=decode(mode,raw,torch,np);stage('IMAGE_FORWARD_SLOT_'+str(item['slot']));e=model.encode_image(tensor.unsqueeze(0),normalize=False)
   if list(e.shape)!=[1,512]or e.dtype!=torch.float32 or str(e.device)!='cpu'or not bool(torch.isfinite(e).all())or not bool((e.norm(dim=-1)>0).all())or not bool(torch.isfinite(e.norm(dim=-1)).all()):raise ValueError('EXACT_FINITE_NONZERO_FEATURE')
   if p.read_bytes()!=raw:raise ValueError('INPUT_AFTER_CHANGED')
   rows.append(e[0]);checks.append(dict(slot=item['slot'],bytes=len(raw),SHA256=h,working_tensor_byte_identical=True))
  stacked=torch.stack(rows).contiguous();raw=stacked.numpy().astype('<f4',copy=False).tobytes();Path(destination).open('xb').write(raw)
 if len(raw)!=16384 or any(p.grad is not None for p in model.parameters()):raise ValueError('OUTPUT_OR_GRADIENT')
 return dict(shape=[8,512],bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),dtype='LE_F32',input_roundtrip_checks=checks,forward_rows=8,all_parameter_gradients_absent=True,CPU_only=True,no_text_forward_or_class_headings=True)
