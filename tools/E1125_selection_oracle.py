"""Independent forward absorbing calculation with explicit surviving-mass bound."""
import time
from math import log2,fsum
import numpy as np
from tools.E1124_line_oracle import LineOracle
from tools.E1112_word_oracle import S,END
def absorbing(snapshot,deadline=None):
    oracle=LineOracle(snapshot);gs=oracle.glyphs;a_values=(S,' ',*gs);na=len(a_values);ng=len(gs)
    glyph=np.empty((na,ng,ng));space=np.empty((na,ng));end=np.empty((na,ng));jump=np.empty((ng,ng))
    for i,a in enumerate(a_values):
        for j,b in enumerate(gs):
            row=oracle.row((a,b));glyph[i,j]=[float(row[u]) for u in gs];space[i,j]=float(row[' ']);end[i,j]=float(row[END])
    for j,b in enumerate(gs):jump[j]=[float(oracle.row((b,' '))[u]) for u in gs]
    mass=np.zeros((2,na,ng));mass[0,0]=[float(oracle.first[u]) for u in gs];success=0.;failure=0.
    for step in range(100000):
        remaining=float(mass.sum())
        if remaining<=1e-13:break
        if deadline is not None and time.monotonic()>deadline:raise TimeoutError('Registered audit phase cap')
        crossing=np.sum(mass*space[None,:,:],axis=1)
        success+=float(crossing[1].sum());failure+=float(np.sum(mass*end[None,:,:]))
        new=np.zeros_like(mass)
        for c in (0,1):new[c,2:,:]=np.einsum('ab,abu->bu',mass[c],glyph)
        new[1,1,:]+=crossing[0]@jump;mass=new
        if abs(success+failure+float(mass.sum())-1)>1e-11:raise ArithmeticError('Absorbing mass conservation failure')
    else:raise ArithmeticError('Fixed iteration cap exceeded; preserve failure')
    remaining=float(mass.sum());mid=success+remaining/2
    assert 0<success<=mid<=success+remaining<1
    return dict(probability=mid,log2_probability=log2(mid),lower=success,upper=success+remaining,remaining_active_mass=remaining,
        absorbed_failure=failure,steps=step,mass_residual=success+failure+remaining-1)
