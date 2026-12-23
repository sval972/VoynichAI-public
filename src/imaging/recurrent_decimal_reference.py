"""Independent high-precision ordinary tanh BiRNN forward reference only."""
from decimal import Decimal,localcontext
import numpy as np

def decimal_forward(X,P,precision=75):
 if type(precision) is not int or not 50<=precision<=150:raise ValueError('Declared decimal precision50..150 required')
 X=np.asarray(X);T,D=X.shape;H=P['Uf'].shape[0]
 if not 1<=T<=512 or P['Wf'].shape!=(D,H) or P['Wb'].shape!=(D,H) or P['Uf'].shape!=(H,H) or P['Ub'].shape!=(H,H) or P['Wo'].shape!=(2*H+1,32) or not np.isfinite(X).all() or not all(np.isfinite(v).all() for v in P.values()):raise ValueError('Finite matching fixed model dimensions required')
 with localcontext() as context:
  context.prec=precision
  A=[[Decimal.from_float(float(v)) for v in row] for row in X];weights={k:[[Decimal.from_float(float(v)) for v in row] for row in value] for k,value in P.items()};zero=Decimal(0);one=Decimal(1);two=Decimal(2);states={}
  for suffix,order in (('f',range(T)),('b',range(T-1,-1,-1))):
   hidden=[[zero for j in range(H)] for t in range(T)];past=[zero for j in range(H)]
   for t in order:
    current=[]
    for j in range(H):
     value=sum((A[t][d]*weights['W'+suffix][d][j] for d in range(D)),zero)+sum((past[k]*weights['U'+suffix][k][j] for k in range(H)),zero);e=(-two*abs(value)).exp();h=(one-e)/(one+e);current.append(-h if value<0 else h)
    hidden[t]=current;past=current
   states[suffix]=hidden
  logits=[]
  for t in range(T):
   row=states['f'][t]+states['b'][t]+[one];logits.append([sum((row[j]*weights['Wo'][j][c] for j in range(2*H+1)),zero) for c in range(32)])
 return logits,states
