import math
PAGES=[16,31];DPI=400
def schedule(pages,dpi):
    if type(pages) is not list or any(type(x) is not int for x in pages) or pages!=PAGES or type(dpi) is not int or dpi!=DPI:raise ValueError('fixed window')
    return True
def pixels(w,h,rot,unit):
    from fractions import Fraction
    if type(w) not in [int,float] or type(h) not in [int,float] or not math.isfinite(w) or not math.isfinite(h) or min(w,h)<=0 or type(rot) is not int or rot%90 or type(unit) not in [int,float] or unit!=1:raise ValueError('geometry')
    values=[Fraction(str(x))*Fraction(400,72) for x in [w,h]]
    shape=[(v.numerator+v.denominator-1)//v.denominator for v in values]
    if rot%360 in [90,270]:shape.reverse()
    if shape[0]*shape[1]>24000000:raise ValueError('page pixel bound')
    return shape

def aggregate(rows):
    value=sum(r['pixels'][0]*r['pixels'][1]*3 for r in rows)
    if value>402653184:raise ValueError('aggregate RGB bound')
    return value
def observation(o,row):
    if type(o) is not dict or any(o.get(k)!=row[k] for k in ['PDF_page','path','sha256','pixels']) or o.get('view_status') not in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED']:return False
    if type(o.get('printed_page_labels')) is not list or any(type(x) is not str for x in o['printed_page_labels']):return False
    for key in ['observations','inferences','unknowns']:
        if type(o.get(key)) is not list or any(type(x) is not str for x in o[key]):return False
    if type(o.get('visible_literals')) is not list:return False
    return all(type(x) is dict and type(x.get('text')) is str and bool(x['text']) and type(x.get('role')) is str and x.get('confidence') in ['HIGH','MEDIUM','LOW'] for x in o['visible_literals'])

from tools.E828_identity import identity
