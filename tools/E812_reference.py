"""Independent containment and fixed six-role schema; no producer import."""
import re

def rectangle(x,size):
    if not isinstance(x,list) or len(x)!=4 or any(type(v)!=int for v in x):return False
    left,top,right,bottom=x
    return left>=0 and top>=0 and right>left and bottom>top and right<=size[0] and bottom<=size[1]

def within(a,b):
    return min(a[0],b[0])==b[0] and min(a[1],b[1])==b[1] and max(a[2],b[2])==b[2] and max(a[3],b[3])==b[3]

def selection(r):
    if not isinstance(r,dict) or type(r.get('PDF_page'))!=int or r['PDF_page']!=13:return False
    if r.get('path')!='results/E807/v1/render/pages/page-13.png':return False
    h=r.get('sha256');p=r.get('pixels')
    return isinstance(h,str) and re.fullmatch('[0-9a-f]{64}',h) is not None and isinstance(p,list) and len(p)==2 and all(type(v)==int and v>=1 for v in p)

def annotation(o,r):
    if not isinstance(o,dict):return False
    for k in ('PDF_page','path','sha256','pixels'):
        if k not in o or o[k]!=r[k]:return False
    if o.get('repeated_known_development') is not True:return False
    status=o.get('view_status')
    if status not in ('COMPLETE','PARTIAL','TRUNCATED','UNREADABLE'):return False
    for k in ('observations','inferences','unknowns'):
        if not isinstance(o.get(k),list) or any(not isinstance(v,str) for v in o[k]):return False
    xs=o.get('figures')
    if not isinstance(xs,list):return False
    if status!='COMPLETE':return xs==[]
    if len(xs)!=6:return False
    expected=[(1,'a','left','lower'),(2,'e','left','middle'),(3,'i','left','upper'),(4,'o','right','upper'),(5,'u','right','middle'),(6,None,'right','lower')]
    for f,t in zip(xs,expected):
        if not isinstance(f,dict) or type(f.get('slot'))!=int or tuple(f.get(k) for k in ('slot','vowel','side','level'))!=t:return False
        if not isinstance(f.get('label'),str) or f['label']=='':return False
        if f.get('confidence') not in ('HIGH','MEDIUM','LOW','UNKNOWN') or type(f.get('whole_complete'))!=bool:return False
        if not isinstance(f.get('unknowns'),list) or any(not isinstance(v,str) for v in f['unknowns']):return False
        whole=f.get('whole')
        if not rectangle(whole,r['pixels']):return False
        for key in ('body_hint','affix_hint'):
            x=f.get(key)
            if x is None:
                if f['confidence']!='UNKNOWN':return False
            elif not rectangle(x,r['pixels']) or not within(x,whole):return False
    return True

def readiness(o,r):
    if not annotation(o,r):raise ValueError('invalid roles')
    if o['view_status']!='COMPLETE':return 'PARTIAL'
    for f in o['figures']:
        if not f['whole_complete'] or f['confidence'] not in ('HIGH','MEDIUM') or f['body_hint'] is None or f['affix_hint'] is None:return 'PARTIAL'
    return 'SOURCE_ROLE_HINTS_ONLY'
