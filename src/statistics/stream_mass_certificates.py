"""Exact certificates about an artificial stream-mass model; no semantic confidence."""
from fractions import Fraction as F

def exact(x):
 if isinstance(x,bool) or not isinstance(x,(int,F)) or x<0:raise ValueError('nonnegative exact rational')
 return F(x)

def classify(total,truth,selected,best,same):
 z,t,s,b=map(exact,(total,truth,selected,best))
 if type(same)is not bool:raise ValueError('literal equality flag')
 if not(0<t<=z and 0<s<=z and 0<b<=s):raise ValueError('positive retained weights')
 if (same and t!=s) or (not same and t+s>z):raise ValueError('equal or disjoint stream consistency')
 status='correct' if same else 'score_defect' if s>t else 'search_defect' if t>s else 'inconclusive_tie'
 return dict(category=status,truth_cannot_be_mass_maximizer=not same and s>t,selected_cannot_be_mass_maximizer=not same and t>s,truth_unique_mass_maximizer_certified=2*t>z,truth_at_least_half=2*t>=z,truth_selected_mass_equal=t==s)