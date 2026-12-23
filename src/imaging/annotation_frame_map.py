"""Exact declared annotation-frame map; no image/label inference or fitting."""
from fractions import Fraction
import csv,io

FIELDS=['paragraph','origin_x','origin_y','scale','offset_dx','offset_dy','role']

def exact_number(value):
    if type(value) in (int,Fraction):return Fraction(value)
    if type(value) is str:
        # CSV decimal/scientific notation is allowed; finite rationals only.
        try:return Fraction(value)
        except (ValueError,ZeroDivisionError):pass
    raise ValueError('Exact finite coordinate required; binary floats/bools forbidden')

def selected_transform(raw,region_id):
    if type(region_id) is not int:raise ValueError('Integer region ID required')
    reader=csv.DictReader(io.StringIO(raw));rows=list(reader)
    if reader.fieldnames!=FIELDS:raise ValueError('Source CSV columns differ')
    if any(None in r or any(v is None for v in r.values()) for r in rows):raise ValueError('Malformed CSV row')
    # The selected source uses an integer decimal ID, not an invented P-prefix convention.
    matches=[r for r in rows if r['paragraph'].strip()==str(region_id)]
    if len(matches)!=1:raise ValueError('Selected region absent/nonunique under fixed ID convention')
    r=matches[0];values={k:exact_number(r[k]) for k in FIELDS[1:-1]}
    if values['scale']<=0:raise ValueError('Nonpositive coordinate scale')
    return dict(region_id=region_id,**values)

def forward(point,t):
    if type(point) not in (list,tuple) or len(point)!=2:raise ValueError('Two coordinates required')
    x,y=map(exact_number,point);s=exact_number(t['scale'])
    if s<=0:raise ValueError('Nonpositive scale')
    return (exact_number(t['origin_x'])+exact_number(t['offset_dx'])+x/s,
            exact_number(t['origin_y'])+exact_number(t['offset_dy'])+y/s)

def inverse(point,t):
    x,y=map(exact_number,point);s=exact_number(t['scale'])
    if s<=0:raise ValueError('Nonpositive scale')
    return ((x-exact_number(t['origin_x'])-exact_number(t['offset_dx']))*s,
            (y-exact_number(t['origin_y'])-exact_number(t['offset_dy']))*s)

def map_polygon(points,t):
    if type(points) is not list or len(points)<3:raise ValueError('At least three candidate vertices required')
    mapped=[forward(p,t) for p in points];xs=[p[0] for p in mapped];ys=[p[1] for p in mapped]
    box=(min(xs),min(ys),max(xs),max(ys))
    if box[2]<=box[0] or box[3]<=box[1]:raise ValueError('Degenerate polygon envelope')
    return mapped,box
