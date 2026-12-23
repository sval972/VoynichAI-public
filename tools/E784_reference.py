import re,hashlib,math
from urllib.parse import urlparse
def delivery_location(receipt,identity,filename):
    if receipt.get('status') not in [301,302,307,308] or receipt.get('error') is not None or receipt.get('url')!=receipt.get('resolved_url'):return None
    transfer=receipt.get('stream') or {}
    if not (transfer.get('complete') and transfer.get('eof_seen') and transfer.get('termination')=='eof' and transfer.get('exception') is None):return None
    locations=[value for name,value in receipt.get('headers',[]) if name.casefold()=='location']
    if len(locations)!=1 or not isinstance(locations[0],str):return None
    literal=locations[0]
    if re.search(r'[^\x21-\x7e]',literal) or '?' in literal or '#' in literal:return None
    try:
        parsed=urlparse(literal)
        if parsed.scheme!='https' or parsed.username is not None or parsed.password is not None or parsed.port not in (None,443) or parsed.query or parsed.fragment or parsed.params:return None
        host=parsed.hostname or ''
        if host!='archive.org' and re.fullmatch('[a-z0-9.-]+\\.archive\\.org',host) is None:return None
        tail=identity+'/'+filename
        if not parsed.path.endswith('/'+tail):return None
        prefix=parsed.path[:-len(tail)]
        if prefix not in ['/download/','/items/'] and re.fullmatch('/[0-9]+/items/',prefix) is None:return None
    except ValueError:return None
    return literal
def source_entity_ready(r,raw,entry):
    s=r.get('stream') or {}
    transport=r.get('status')==200 and r.get('url')==r.get('resolved_url') and r.get('content_type')=='application/pdf' and r.get('error') is None and r.get('content_encoding','identity').casefold() in ('','identity')
    flags=s.get('complete') and s.get('eof_seen') and s.get('termination')=='eof' and s.get('exception') is None and s.get('automatic_retry') is False and s.get('unclassified_error_fragments_appended_to_entity') is False and s.get('declared_length_matches') is not False
    return bool(transport and flags and raw.startswith(b'%PDF-') and len(raw)==int(entry['size']) and hashlib.md5(raw).hexdigest()==entry['md5'] and hashlib.sha1(raw).hexdigest()==entry['sha1'])
def dimensions(width,height,rotation,unit):
    if isinstance(width,bool) or isinstance(height,bool) or not isinstance(width,(int,float)) or not isinstance(height,(int,float)) or not math.isfinite(width) or not math.isfinite(height) or min(width,height)<=0:raise ValueError('box')
    if type(rotation)!=int or rotation%90!=0 or type(unit) not in (int,float) or unit!=1:raise ValueError('rotation/unit')
    shape=[math.ceil(width*2),math.ceil(height*2)]
    if rotation%180:shape.reverse()
    if math.prod(shape)>20000000:raise ValueError('bound')
    return shape
