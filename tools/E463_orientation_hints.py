from decimal import Decimal
from fractions import Fraction as F
import math
def exact(v):
    if type(v) not in (int,Decimal) or (type(v) is Decimal and not v.is_finite()):raise ValueError('Finite source numeric value required')
    return F(v)
def delta(a,b):return abs((a-b+180)%360-180)
def angle(points):
    dx=points[1][0]-points[0][0];dy=points[1][1]-points[0][1]
    if dx==0 and dy==0:return None
    return math.degrees(math.atan2(float(dy),float(dx)))
def extract(record):
    if type(record.get('id')) is not int:raise ValueError('Integer ID required')
    inc=exact(record['inclination']);rc=record['ringCenter']
    if type(rc) is not dict:raise ValueError('Ring center object required')
    center=[exact(rc['cx']),exact(rc['cy'])];vec=record['wordVec']
    if type(vec) is not list or len(vec)!=4:raise ValueError('Four numeric vector values required')
    values=list(map(exact,vec));endpoint=[exact(record[k]) for k in ['x1','y1','x2','y2']];pairs=[[values[0],values[1]],[values[2],values[3]]];grouped=[[values[0],values[2]],[values[1],values[3]]];end=[[endpoint[0],endpoint[1]],[endpoint[2],endpoint[3]]];angles=dict(XYpairs=angle(pairs),groupedXY=angle(grouped),endpoints=angle(end));residuals={order+'_'+unit:None if angles[order] is None else delta(angles[order],float(inc) if unit=='degrees' else math.degrees(float(inc))) for order in ['XYpairs','groupedXY'] for unit in ['degrees','radians']}
    return dict(id=record['id'],inclination_fraction=str(inc),ring_center_fraction=list(map(str,center)),word_vector_fraction=list(map(str,values)),endpoint_fields_fraction=list(map(str,endpoint)),word_vector_equals_endpoint_fields=values==endpoint,angles_degrees=angles,convention_residuals_degrees=residuals)
