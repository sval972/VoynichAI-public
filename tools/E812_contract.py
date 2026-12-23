VOWELS=['a','e','i','o','u',None]
SIDES=['left','left','left','right','right','right']
LEVELS=['lower','middle','upper','upper','middle','lower']

def rectangle(b,pixels):
    return type(b) is list and len(b)==4 and all(type(v) is int for v in b) and 0<=b[0]<b[2]<=pixels[0] and 0<=b[1]<b[3]<=pixels[1]

def within(a,b):return b[0]<=a[0]<a[2]<=b[2] and b[1]<=a[1]<a[3]<=b[3]

def selection(r):
    return type(r) is dict and type(r.get('PDF_page')) is int and r['PDF_page']==13 and r.get('path')=='results/E807/v1/render/pages/page-13.png' and type(r.get('sha256')) is str and len(r['sha256'])==64 and all(c in '0123456789abcdef' for c in r['sha256']) and type(r.get('pixels')) is list and len(r['pixels'])==2 and all(type(x) is int and x>0 for x in r['pixels'])

def annotation(o,r):
    if type(o) is not dict or any(o.get(k)!=r[k] for k in ['PDF_page','path','sha256','pixels']) or o.get('repeated_known_development') is not True or o.get('view_status') not in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED']:return False
    for k in ['observations','inferences','unknowns']:
        if type(o.get(k)) is not list or any(type(s) is not str for s in o[k]):return False
    figures=o.get('figures')
    if type(figures) is not list:return False
    if o['view_status']!='COMPLETE':return figures==[]
    if len(figures)!=6:return False
    for i,f in enumerate(figures):
        if type(f) is not dict or type(f.get('slot')) is not int or f['slot']!=i+1 or f.get('vowel')!=VOWELS[i] or f.get('side')!=SIDES[i] or f.get('level')!=LEVELS[i]:return False
        if type(f.get('label')) is not str or not f['label'] or f.get('confidence') not in ['HIGH','MEDIUM','LOW','UNKNOWN'] or type(f.get('whole_complete')) is not bool:return False
        if type(f.get('unknowns')) is not list or any(type(s) is not str for s in f['unknowns']):return False
        if not rectangle(f.get('whole'),r['pixels']):return False
        for k in ['body_hint','affix_hint']:
            b=f.get(k)
            if b is None:
                if f['confidence']!='UNKNOWN':return False
            elif not rectangle(b,r['pixels']) or not within(b,f['whole']):return False
    return True

def readiness(o,r):
    if not annotation(o,r):raise ValueError('annotation')
    if o['view_status']!='COMPLETE':return 'PARTIAL'
    return 'SOURCE_ROLE_HINTS_ONLY' if all(f['whole_complete'] and f['confidence'] in ['HIGH','MEDIUM'] and f['body_hint'] is not None and f['affix_hint'] is not None for f in o['figures']) else 'PARTIAL'
