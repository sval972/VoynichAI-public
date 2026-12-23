"""Exact fixed-string mass scaling; does not rank unexamined candidate strings."""
from fractions import Fraction as F

def rescale(mass,length,per_letter):
    if isinstance(mass,bool) or not isinstance(mass,(int,F)) or mass<0:raise ValueError('exact nonnegative mass')
    if type(length)is not int or length<0:raise ValueError('literal nonnegative emitted length')
    if isinstance(per_letter,bool) or not isinstance(per_letter,(int,F)) or per_letter<=0:raise ValueError('exact positive per-letter factor')
    return F(mass)*F(per_letter)**length

def compare(truth_mass,selected_mass,truth_length,selected_length,per_letter):
    t=rescale(truth_mass,truth_length,per_letter);s=rescale(selected_mass,selected_length,per_letter)
    return dict(truth_mass=t,selected_mass=s,relation='truth_above' if t>s else 'selected_above' if s>t else 'tie')
