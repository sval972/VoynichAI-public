import torch
from tools.E403_finer_reader import FinerReader
def ctc64(logits,target):
    lp=logits.to(device='cpu',dtype=torch.float64).log_softmax(2)
    return torch.nn.functional.ctc_loss(lp,torch.tensor(target,dtype=torch.int64),torch.tensor([len(lp)]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)/max(1,len(target))
def chain64(a,state,target,device,dtype):
    m=FinerReader(4).to(device=device,dtype=dtype);m.load_state_dict(state);m.train();x=torch.tensor(a,device=device,dtype=dtype,requires_grad=True);logits=m(x);logits.retain_grad();loss=ctc64(logits,target);loss.backward()
    return dict(loss=float(loss.detach()),logits=logits.detach()[:,0,:].cpu().double().numpy(),logit_gradient=logits.grad[:,0,:].cpu().double().numpy(),input_gradient=x.grad.cpu().double().numpy(),parameter_gradients={k:p.grad.cpu().double().numpy() for k,p in m.named_parameters()})
