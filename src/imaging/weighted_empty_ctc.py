"""A fixed coefficient on empty-target CTC, without changing normalization."""
import numpy as np
from src.imaging.nonlinear_ctc import objective_gradients


def weighted_empty_objective(X,parameters,target,empty_multiplier):
    if not isinstance(empty_multiplier,(int,np.integer)) or isinstance(empty_multiplier,(bool,np.bool_)) or empty_multiplier not in (1,4):
        raise ValueError('registered fixed empty multiplier1 or4 required')
    loss,gradient=objective_gradients(X,parameters,target)
    coefficient=empty_multiplier if len(target)==0 else 1
    return coefficient*loss,{k:coefficient*v for k,v in gradient.items()}
