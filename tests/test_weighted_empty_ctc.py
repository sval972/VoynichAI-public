import unittest
import numpy as np
from src.imaging.nonlinear_ctc import initialize,objective_gradients
from src.imaging.weighted_empty_ctc import weighted_empty_objective

class WeightedEmptyTests(unittest.TestCase):
    def setUp(self):
        self.X=np.array([[.2,-.3,1.],[.4,.1,1.],[-.2,.4,1.]])
        self.P=initialize(3,2,3,165003)

    def test_empty_finite_derivatives_both_coefficients(self):
        for factor in (1,4):
            loss,G=weighted_empty_objective(self.X,self.P,[],factor)
            for key in self.P:
                for index in np.ndindex(self.P[key].shape):
                    value=self.P[key][index];eps=1e-6
                    self.P[key][index]=value+eps;plus=weighted_empty_objective(self.X,self.P,[],factor)[0]
                    self.P[key][index]=value-eps;minus=weighted_empty_objective(self.X,self.P,[],factor)[0]
                    self.P[key][index]=value
                    self.assertAlmostEqual(G[key][index],(plus-minus)/(2*eps),places=7)

    def test_real_target_unchanged(self):
        base,g=objective_gradients(self.X,self.P,[1,2])
        for factor in (1,4):
            loss,G=weighted_empty_objective(self.X,self.P,[1,2],factor);self.assertEqual(loss,base)
            for key in g:np.testing.assert_array_equal(G[key],g[key])

    def test_empty_length_normalization_preserved(self):
        base,g=objective_gradients(self.X,self.P,[]);loss,G=weighted_empty_objective(self.X,self.P,[],4)
        self.assertEqual(loss,4*base)
        for key in g:np.testing.assert_array_equal(G[key],4*g[key])

    def test_no_parameters_or_input_mutated(self):
        X=self.X.copy();P={k:v.copy() for k,v in self.P.items()};weighted_empty_objective(self.X,self.P,[],4)
        np.testing.assert_array_equal(X,self.X)
        for key in P:np.testing.assert_array_equal(P[key],self.P[key])

    def test_invalid_factor(self):
        for factor in (0,2,8,1.0,True,None):
            with self.assertRaises(ValueError):weighted_empty_objective(self.X,self.P,[],factor)

if __name__=='__main__':unittest.main()
