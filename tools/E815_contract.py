import math
PAGES=[1,2,3,4,5,6,7,8,98,99,100,101,102,103,104,105];DPI=216
def schedule(pages,dpi):
    if type(pages) is not list or any(type(x) is not int for x in pages) or pages!=PAGES or type(dpi) is not int or dpi!=DPI:raise ValueError('fixed window')
    return True
def pixels(w,h,rot,unit):
    if type(w) not in [int,float] or type(h) not in [int,float] or not math.isfinite(w) or not math.isfinite(h) or min(w,h)<=0 or type(rot) is not int or rot%90 or type(unit) not in [int,float] or unit!=1:raise ValueError('geometry')
    shape=[math.ceil(w*3),math.ceil(h*3)]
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

from tools.E815_identity import identity
