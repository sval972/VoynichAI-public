import torch
from torch import nn
def selected_indices(ledger,indices):
    if len(indices)!=len(set(indices)):raise ValueError('Duplicate row')
    for i in indices:
        if type(i) is not int or not 0<=i<len(ledger) or ledger[i]['row_index']!=i or ledger[i]['role']!='TRAIN':raise ValueError('Protected/invalid selection')
    return list(indices)
def materialize_train(f,ledger,indices):
    indices=selected_indices(ledger,indices)
    t=f.read_row_group(0,columns=['text','im'])
    # Never materialize the mixed full group; protected slots remain internal codec values.
    selected=t.take(indices);assert selected.num_rows==len(indices) and selected.column_names==['text','im']
    return selected.to_pylist()
class Reader(nn.Module):
    def __init__(self,classes):
        super().__init__();self.cnn=nn.Sequential(nn.Conv2d(1,16,3,padding=1),nn.ReLU(),nn.MaxPool2d((2,2)),nn.Conv2d(16,32,3,padding=1),nn.ReLU(),nn.MaxPool2d((2,1)),nn.Conv2d(32,64,3,padding=1),nn.ReLU());self.rnn=nn.GRU(64,64,bidirectional=True);self.out=nn.Linear(128,classes)
    def forward(self,x):
        y=self.cnn(x).mean(2).permute(2,0,1);y,_=self.rnn(y);return self.out(y)
def minimum_steps(target):return len(target)+sum(a==b for a,b in zip(target,target[1:]))
def objective(logits,target):
    if not target or logits.shape[0]<minimum_steps(target):raise ValueError('Infeasible/empty label')
    lp=logits.float().cpu().log_softmax(2);y=torch.tensor(target,dtype=torch.int64)
    return nn.functional.ctc_loss(lp,y,torch.tensor([len(lp)]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)/len(target)
