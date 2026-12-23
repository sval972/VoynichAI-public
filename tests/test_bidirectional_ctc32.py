import unittest, itertools
import numpy as np
from src.imaging.bidirectional_ctc32 import initialize_bidirectional32,forward_bidirectional32,backward_bidirectional32,objective_bidirectional32,parameter_count_bidirectional32
from tools.source2_verification_helpers import graph_probability
from src.imaging.nonlinear_ctc import JointAdam

class BidirectionalCTC32Tests(unittest.TestCase):
    def example(self,T=4,D=3,H=2):
        X=np.random.default_rng(176003).normal(0,.2,(T,D));X[:,-1]=1
        return X,initialize_bidirectional32(D,H,176001)

    def test_every_parameter_derivative(self):
        for target in ([],[30],[31,31]):
            X,P=self.example();loss,G=objective_bidirectional32(X,P,target);eps=1e-5
            for key in P:
                for index in np.ndindex(P[key].shape):
                    old=P[key][index];P[key][index]=old+eps;plus=objective_bidirectional32(X,P,target)[0];P[key][index]=old-eps;minus=objective_bidirectional32(X,P,target)[0];P[key][index]=old
                    self.assertAlmostEqual(G[key][index],(plus-minus)/(2*eps),delta=1e-7)

    def test_input_derivative(self):
        X,P=self.example();logits,cache=forward_bidirectional32(X,P);g=np.random.default_rng(176002).normal(size=logits.shape);G,dx=backward_bidirectional32(g,cache,P);eps=1e-5
        for t,d in itertools.product(range(len(X)),range(X.shape[1]-1)):
            old=X[t,d];X[t,d]=old+eps;plus=float((forward_bidirectional32(X,P)[0]*g).sum());X[t,d]=old-eps;minus=float((forward_bidirectional32(X,P)[0]*g).sum());X[t,d]=old
            self.assertAlmostEqual(dx[t,d],(plus-minus)/(2*eps),delta=1e-7)

    def test_independent_graph_loss(self):
        X,P=self.example()
        for target in ([],[1],[30,31],[31,31]):
            logits=forward_bidirectional32(X,P)[0];expected=-graph_probability(logits,target)*(4/len(X) if not target else 1/len(target));self.assertAlmostEqual(objective_bidirectional32(X,P,target)[0],expected,places=12)

    def test_time_reversal(self):
        X,P=self.example();Q={'Wf':P['Wb'],'Uf':P['Ub'],'Wb':P['Wf'],'Ub':P['Uf'],'Wo':np.concatenate((P['Wo'][2:4],P['Wo'][:2],P['Wo'][4:]),axis=0)}
        np.testing.assert_allclose(forward_bidirectional32(X,P)[0],forward_bidirectional32(X[::-1],Q)[0][::-1],atol=1e-12,rtol=1e-12)

    def test_one_time_step_has_zero_recurrent_gradients(self):
        X,P=self.example(T=1);loss,G=objective_bidirectional32(X,P,[30]);np.testing.assert_array_equal(G['Uf'],np.zeros((2,2)));np.testing.assert_array_equal(G['Ub'],np.zeros((2,2)))

    def test_exact_parameter_counts(self):
        self.assertEqual(parameter_count_bidirectional32(41,24),4688);self.assertEqual(parameter_count_bidirectional32(81,18),4748)

    def test_optimizer_full_state_resume(self):
        X,P=self.example();opt=JointAdam(P)
        for target in ([30],[]):opt.update(P,objective_bidirectional32(X,P,target)[1])
        Q={k:v.copy() for k,v in P.items()};other=JointAdam(Q);other.steps=opt.steps;other.m={k:v.copy() for k,v in opt.m.items()};other.v={k:v.copy() for k,v in opt.v.items()};opt.update(P,objective_bidirectional32(X,P,[31])[1]);other.update(Q,objective_bidirectional32(X,Q,[31])[1])
        for k in P:np.testing.assert_array_equal(P[k],Q[k]);np.testing.assert_array_equal(opt.m[k],other.m[k]);np.testing.assert_array_equal(opt.v[k],other.v[k])

    def test_long_empty_time(self):
        X,P=self.example(T=512,D=2,H=1);loss,G=objective_bidirectional32(X,P,[]);self.assertTrue(np.isfinite(loss));self.assertTrue(all(np.isfinite(v).all() for v in G.values()))

    def test_infeasible_repeat_rejected(self):
        X,P=self.example(T=2)
        with self.assertRaises(ValueError):objective_bidirectional32(X,P,[31,31])

    def test_nonconstant_bias_rejected(self):
        X,P=self.example();X[2,-1]=0
        with self.assertRaises(ValueError):forward_bidirectional32(X,P)

    def test_invalid_dimensions_values_keys(self):
        X,P=self.example()
        for bad in (np.zeros((0,3)),np.ones((513,3)),np.ones((3,4))):
            with self.assertRaises(ValueError):forward_bidirectional32(bad,P)
        for value in (np.inf,np.nan,10001):
            Q={k:v.copy() for k,v in P.items()};Q['Wf'][0,0]=value
            with self.assertRaises(ValueError):forward_bidirectional32(X,Q)
        with self.assertRaises(ValueError):forward_bidirectional32(X,{k:v for k,v in P.items() if k!='Uf'})

    def test_no_mutation(self):
        X,P=self.example();oldX=X.copy();old={k:v.copy() for k,v in P.items()};objective_bidirectional32(X,P,[30,31]);np.testing.assert_array_equal(X,oldX)
        for k in P:np.testing.assert_array_equal(P[k],old[k])

if __name__=='__main__':unittest.main()
