"""Same raw annotation convention; exact ROI planning is not glyph truth."""
from fractions import Fraction as F
from math import floor,ceil
from tools.E443_fixed_projection import number
def context_plan(envelope,original,working,margin=39):
    if len(envelope)!=4 or len(original)!=2 or len(working)!=2 or any(type(v) is not int or v<=0 for v in original+working) or type(margin) is not int or margin<0:raise ValueError('Valid envelope/sizes/integer margin required')
    a,b,c,d=map(number,envelope)
    if not(a<c and b<d):raise ValueError('Positive raw envelope required')
    raw=[a-margin,b-margin,c+margin,d+margin];mapped=[raw[0]*working[0]/original[0],raw[1]*working[1]/original[1],raw[2]*working[0]/original[0],raw[3]*working[1]/original[1]];box=[floor(mapped[0]),floor(mapped[1]),ceil(mapped[2]),ceil(mapped[3])];clipped=[max(0,box[0]),max(0,box[1]),min(working[0],box[2]),min(working[1],box[3])];empty=clipped[2]<=clipped[0] or clipped[3]<=clipped[1]
    return dict(raw_expanded_edge_envelope_fraction=list(map(str,raw)),working_expanded_edge_envelope_fraction=list(map(str,mapped)),unclipped_working_box=box,clipped_working_box=clipped,clipping_applied=box!=clipped,empty=empty,permitted=box==clipped and not empty,edge_scale_without_center_offset=True)
