"""Independent exact first-event probabilities from complete sourceword actions."""
from fractions import Fraction as F

def actual_first_event(word,observed,c):
 if not word or not observed:return None
 k=min(c['bound'],len(word));mask=[i for i,(s,u) in enumerate(c['rules']) if word.startswith(s)];numerator=F(int(word[0]==observed[0]))+sum(observed.startswith(u) for u in c['units'])*k*c['background']+sum((c['weights'][i] for i in mask if observed.startswith(c['rules'][i][1])),F());denominator=F(1)+len(c['units'])*k*c['background']+sum((c['weights'][i] for i in mask),F());return numerator/denominator
