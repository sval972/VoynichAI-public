from pathlib import Path
import sys,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.E427_numpy_network import conv_relu,pool2,height_to_features,forward_layers
class Network(unittest.TestCase):
    def test_conv_scalar_oracle(self):
        x=np.arange(12).reshape(1,3,4)-4;w=np.arange(9).reshape(1,1,3,3)-3;b=np.array([2]);r=conv_relu(x,w,b);expected=np.zeros((1,3,4))
        for y in range(3):
            for z in range(4):
                total=2
                for a in range(3):
                    for c in range(3):
                        yy,zz=y+a-1,z+c-1
                        if 0<=yy<3 and 0<=zz<4:total+=x[0,yy,zz]*w[0,0,a,c]
                expected[0,y,z]=max(0,total)
        np.testing.assert_array_equal(r,expected)
    def test_multichannel(self):
        x=np.array([[[2]],[[3]]]);w=np.array([[[[4]],[[5]]]]);np.testing.assert_array_equal(conv_relu(x,w,np.array([-1])),np.array([[[22]]]))
    def test_pool_floor(self):np.testing.assert_array_equal(pool2(np.arange(15).reshape(1,3,5)),np.array([[[6,8]]]))
    def test_height_order(self):np.testing.assert_array_equal(height_to_features(np.arange(6).reshape(2,3,1))[:,0,0],np.array([0,3,1,4,2,5]))
    def test_refusal(self):
        with self.assertRaises(ValueError):conv_relu(np.zeros((1,3,3)),np.zeros((1,1,2,2)),np.zeros(1))
        with self.assertRaises(ValueError):pool2(np.zeros((1,1,2)))
        with self.assertRaises(ValueError):forward_layers(np.zeros((1,2,2)),{},'[1,2,0,1 X{bad}1]')
if __name__=='__main__':unittest.main()
