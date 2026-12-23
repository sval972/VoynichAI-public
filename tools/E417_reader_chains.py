import torch
from tools.E402_reader import Reader
from tools.E404_cpu64_loss import ctc64
def chain(a,state,target,device,dtype):
    model=Reader(4).to(device=device,dtype=dtype);model.load_state_dict(state);model.train();x=torch.tensor(a,device=device,dtype=dtype,requires_grad=True);logits=model(x);logits.retain_grad();loss=ctc64(logits,target);loss.backward()
    return dict(loss=float(loss.detach()),logits=logits.detach()[:,0,:].cpu().double().numpy(),logit_gradient=logits.grad[:,0,:].cpu().double().numpy(),input_gradient=x.grad.cpu().double().numpy(),parameter_gradients={k:p.grad.cpu().double().numpy() for k,p in model.named_parameters()})
