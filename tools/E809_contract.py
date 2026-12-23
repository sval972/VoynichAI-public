import math
PAGES=[33,34,35,36,37,38,39,40,41,42,43,44,45];DPI=216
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

def retained_identity(a,o,h):
    fields={'title':'WORK_TITLE','author':'AUTHOR','date':'DATE'};anchors=a.get('identity_anchors',[])
    good=a.get('P0')=='PASS_SCOPED_PROVENANCE' and a.get('P1')=='PRINTED_IDENTITY_SUPPORTED' and a.get('source_sha256')==h and len(anchors)==3 and o.get('PDF_page')==3
    seen=[]
    for x in anchors:
        key=x.get('field');j=x.get('literal_index');seen.append(key)
        if key not in fields or type(j) is not int or not 0<=j<len(o.get('visible_literals',[])):good=False;continue
        v=o['visible_literals'][j]
        good=good and x.get('PDF_page')==3 and x.get('value')==v.get('text') and x.get('confidence')==v.get('confidence')=='HIGH' and v.get('role')==fields[key] and type(v.get('text')) is str and bool(v['text'])
    good=good and all(type(k) is str for k in seen) and len(set(seen))==3 and set(seen)==set(fields)
    return ('PRIOR_PRINTED_IDENTITY_RETAINED' if good else 'PARTIAL_OR_UNKNOWN'),anchors
