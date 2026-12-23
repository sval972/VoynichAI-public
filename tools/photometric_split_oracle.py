"""Independent direct within-class squared-error minimization; no producer imports."""
from collections import Counter
from fractions import Fraction

def threshold_from_samples(samples):
    counts=Counter(samples)
    if len(counts)<2:return None
    best=None;chosen=None
    for t in range(1,max(counts)+1):
        left=[(v,c) for v,c in counts.items() if v<t]
        right=[(v,c) for v,c in counts.items() if v>=t]
        if not left or not right:continue
        error=Fraction(0)
        for group in [left,right]:
            n=sum(c for v,c in group);s=sum(v*c for v,c in group)
            error+=sum(v*v*c for v,c in group)-Fraction(s*s,n)
        if best is None or error<best:best=error;chosen=t
    return chosen
