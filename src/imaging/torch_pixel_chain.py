"""Tiny qualified source-free pixel chain: optional GPU pixels, CPUdouble CTC."""
import torch
import torch.nn.functional as F

def chain(X,parameters,target=(2,2),device='cpu',dtype=torch.float64):
 x=torch.tensor(X,dtype=dtype,device=device,requires_grad=True);P={k:torch.tensor(a,dtype=dtype,device=device,requires_grad=True) for k,a in parameters.items()};C=F.conv2d(x,P['kernel'],P['conv_bias'],stride=(1,2),padding=1);H=torch.tanh(C);E=H[0].permute(2,0,1).reshape(3,8);Z=E@P['linear']+P['linear_bias'];cpu=Z.to('cpu',dtype=torch.float64);lp=cpu.log_softmax(dim=1).reshape(3,1,32);y=torch.tensor(target,dtype=torch.int64);loss=F.ctc_loss(lp,y,torch.tensor([3]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)*(1/len(target) if target else 4/3);loss.backward();return dict(loss=float(loss.detach()),logits=Z.detach().cpu().double().numpy(),conv=C.detach().cpu().double().numpy(),input_gradient=x.grad.detach().cpu().double().numpy(),gradients={k:v.grad.detach().cpu().double().numpy() for k,v in P.items()})
