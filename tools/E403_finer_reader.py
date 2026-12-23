import torch
from torch import nn
from tools.E402_reader import Reader
class FinerReader(Reader):
    def __init__(self,classes):
        super().__init__(classes);self.cnn[2]=nn.MaxPool2d((2,1))
def configure():
    torch.set_num_threads(1);torch.use_deterministic_algorithms(True);torch.backends.cudnn.benchmark=False;torch.backends.cudnn.deterministic=True;torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
def chain(input_array,state,target,device,dtype):
    m=FinerReader(4).to(device=device,dtype=dtype);m.load_state_dict(state);m.train();x=torch.tensor(input_array,device=device,dtype=dtype,requires_grad=True);logits=m(x);logits.retain_grad()
    lp=logits.cpu().log_softmax(2);loss=torch.nn.functional.ctc_loss(lp,torch.tensor(target,dtype=torch.int64),torch.tensor([len(lp)]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)/max(1,len(target));loss.backward()
    out=dict(loss=float(loss.detach()),logits=logits.detach()[:,0,:].cpu().double().numpy(),logit_gradient=logits.grad[:,0,:].cpu().double().numpy(),input_gradient=x.grad.cpu().double().numpy(),parameter_gradients={k:p.grad.cpu().double().numpy() for k,p in m.named_parameters()})
    return out
