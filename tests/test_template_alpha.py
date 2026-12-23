from math import log
import numpy as np
from src.statistics.template_alpha import fit_alpha_precise


def test_precise_MAP_known_roots_and_no_finite_step_jump_at_half():
    unknown=fit_alpha_precise([(log(.1),-np.inf)]*10,[1.]*10)
    assert abs(unknown['alpha']-1/12)<1e-13
    equal=fit_alpha_precise([(log(.1),log(.1))],[1.])
    plus=fit_alpha_precise([(log(.1),log(.1)+1e-13)],[1.])
    minus=fit_alpha_precise([(log(.1),log(.1)-1e-13)],[1.])
    assert abs(equal['alpha']-.5)<1e-13
    assert abs(plus['alpha']-minus['alpha'])<1e-12


def test_common_density_scale_cancels_and_positive_proposal_root():
    first=fit_alpha_precise([(log(.1),log(.3))]*8,[1.]*8)
    shifted=fit_alpha_precise([(log(.1)-700,log(.3)-700)]*8,[1.]*8)
    assert abs(first['alpha']-shifted['alpha'])<1e-13
    # Compare with a separately evaluated derivative at the reported solution.
    a=first['alpha']
    derivative=8*(.3-.1)/((1-a)*.1+a*.3)+1/a-1/(1-a)
    assert abs(derivative)<1e-10 and .5<a<1
