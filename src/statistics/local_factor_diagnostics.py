"""Complete Boolean score decompositions and fixed-length local event support."""
from math import fsum


def mobius(values,bits):
    if type(bits) is not int or not 0<=bits<=12 or set(values)!=set(range(1<<bits)):
        raise ValueError('Complete finite Boolean cube required')
    coefficients={}
    for mask in range(1<<bits):
        subsets=[s for s in range(1<<bits) if s&mask==s]
        coefficients[mask]=fsum((-1 if (mask.bit_count()-s.bit_count())%2 else 1)*values[s] for s in subsets)
    return coefficients


def local_footprint(base,alternate,order):
    if len(base)!=len(alternate):raise ValueError('Equal-length category sequences required')
    if type(order) is not int or order<0:raise ValueError('Nonnegative integer context required')
    n=len(base)
    return sorted({i for j,(a,b) in enumerate(zip(base,alternate)) if a!=b for i in range(j,min(n,j+order)+1)})
