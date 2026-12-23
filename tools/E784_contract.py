import hashlib,math,re
from urllib.parse import urlsplit
from tools.E765_pdf_gate import ready_pdf
def redirect_target(r,identifier,filename):
    s=r.get('stream') or {}
    if r.get('status') not in (301,302,307,308) or r.get('error') is not None or r.get('resolved_url')!=r.get('url') or not s.get('complete') or not s.get('eof_seen') or s.get('termination')!='eof' or s.get('exception') is not None:return None
    values=[v for k,v in r.get('headers',[]) if k.lower()=='location']
    if len(values)!=1 or type(values[0]) is not str:return None
    value=values[0]
    if any(ord(c)<33 or ord(c)>126 for c in value) or '?' in value or '#' in value:return None
    try:
        u=urlsplit(value)
        if u.scheme!='https' or u.username is not None or u.password is not None or u.port not in [None,443] or u.query or u.fragment:return None
        if not u.hostname or not (u.hostname=='archive.org' or re.fullmatch(r'[a-z0-9.-]+\.archive\.org',u.hostname)):return None
        suffix=re.escape(identifier)+'/'+re.escape(filename)
        if not re.fullmatch(r'/(?:download/|(?:[0-9]+/)?items/)'+suffix,u.path):return None
    except ValueError:return None
    return value
def entity_ready(r,body,entry):
    return bool(ready_pdf(r,body) and (r.get('stream') or {}).get('declared_length_matches') is not False and r.get('content_encoding','identity').lower() in ['','identity'] and len(body)==int(entry['size']) and hashlib.md5(body).hexdigest()==entry['md5'] and hashlib.sha1(body).hexdigest()==entry['sha1'])
def expected_pixels(width,height,rotation,unit):
    if type(width) not in [int,float] or type(height) not in [int,float] or not math.isfinite(width) or not math.isfinite(height) or width<=0 or height<=0 or type(rotation) is not int or rotation%90 or type(unit) not in [int,float] or unit!=1:raise ValueError('geometry NOT_READY')
    w,h=(height,width) if rotation%360 in [90,270] else (width,height)
    pixels=[math.ceil(w*2),math.ceil(h*2)]
    if pixels[0]*pixels[1]>20000000:raise ValueError('pixel bound')
    return pixels
