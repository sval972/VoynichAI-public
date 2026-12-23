import unittest,math
from decimal import Decimal,localcontext
import numpy as np
from src.imaging.recurrent_decimal_reference import decimal_forward
from src.imaging.bidirectional_ctc32 import initialize_bidirectional32,forward_bidirectional32
class DecimalRecurrentTests(unittest.TestCase):
 def test_hand_calculated_one_frame(self):
  P=dict(Wf=np.array([[1.],[0.]]),Wb=np.array([[1.],[0.]]),Uf=np.zeros((1,1)),Ub=np.zeros((1,1)),Wo=np.zeros((3,32)));P['Wo'][:,1]=[1.,2.,.125];z,s=decimal_forward(np.array([[.5,1.]]),P,75)
  with localcontext() as c:c.prec=75;e=Decimal(1).exp();h=(e-1)/(e+1);self.assertLess(abs(z[0][1]-(3*h+Decimal('.125'))),Decimal('1e-70'))
 def test_zero_hidden_output_bias(self):
  P={k:np.zeros_like(v) for k,v in initialize_bidirectional32(3,2,0).items()};P['Wo'][-1]=np.arange(32)/4;z,s=decimal_forward(np.array([[.2,.1,1.]]*3),P,75);self.assertEqual([[float(q) for q in row] for row in z],P['Wo'][-1][None,:].repeat(3,axis=0).tolist())
 def test_precision_agreement_and_float_reference(self):
  X=np.array([[.2,-.1,1.],[.1,.3,1.],[-.3,.1,1.]]);P=initialize_bidirectional32(3,2,10);a,_=decimal_forward(X,P,75);b,_=decimal_forward(X,P,100);ref=forward_bidirectional32(X,P)[0];self.assertLess(max(abs(x-y) for r,s in zip(a,b) for x,y in zip(r,s)),Decimal('1e-60'));self.assertLess(np.max(np.abs(np.array(a,dtype=float)-ref)),1e-12)
 def test_direction_reversal(self):
  X=np.array([[.2,1.],[-.1,1.],[.5,1.]]);P=initialize_bidirectional32(2,2,2);Q=dict(Wf=P['Wb'],Wb=P['Wf'],Uf=P['Ub'],Ub=P['Uf'],Wo=np.concatenate((P['Wo'][2:4],P['Wo'][:2],P['Wo'][-1:]),axis=0));a,_=decimal_forward(X,P,75);b,_=decimal_forward(X[::-1],Q,75);self.assertLess(max(abs(x-y) for r,s in zip(a,b[::-1]) for x,y in zip(r,s)),Decimal('1e-60'))
if __name__=='__main__':unittest.main()
