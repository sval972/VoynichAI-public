"""Frozen E781 producer: request construction and conservative metadata gates."""
import json,re,math
from urllib.parse import urlencode
FIELDS=['identifier','title','date','year','volume','creator','mediatype']
Q='title:hermes AND year:1874 AND mediatype:texts'
SAFE=re.compile(r'[A-Za-z0-9._-]{1,100}',re.ASCII)
def query_pairs():return [('q',Q)]+[('fl[]',f) for f in FIELDS]+[('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')]
def query_url():return 'https://archive.org/advancedsearch.php?'+urlencode(query_pairs())
def metadata_url(identifier):
    if type(identifier) is not str or not SAFE.fullmatch(identifier):raise ValueError('unsafe identifier')
    return 'https://archive.org/metadata/'+identifier
def strict_json(body):
    def pairs(rows):
        d={}
        for k,v in rows:
            if k in d:raise ValueError('duplicate key')
            d[k]=v
        return d
    def nonfinite(x):raise ValueError('nonfinite')
    def finite(x):
        v=float(x)
        if not math.isfinite(v):raise ValueError('nonfinite overflow')
        return v
    return json.loads(body.decode('utf8'),object_pairs_hook=pairs,parse_constant=nonfinite,parse_float=finite)
def http_gate(receipt):
    s=receipt.get('stream') or {}
    return bool(receipt.get('status')==200 and receipt.get('resolved_url')==receipt.get('url') and receipt.get('content_type') in ('application/json','text/json') and receipt.get('content_encoding','identity').lower() in ('','identity') and receipt.get('error') is None and s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and s.get('declared_length_matches') is not False)
def errors(v):return 'error' in v or 'errcode' in v or ('success' in v and v['success'] is not True)
def title_hermes(value):
    a=[value] if type(value) is str else value
    return type(a) is list and all(type(x) is str for x in a) and any(re.search(r'\bHermes\b',x,re.I) for x in a)
def catalogue(body):
    try:v=strict_json(body)
    except (ValueError,UnicodeError):return dict(admitted=False,reason='JSON_NOT_READY')
    if type(v) is not dict or errors(v):return dict(admitted=False,reason='OBJECT_OR_ERROR_NOT_READY')
    h=v.get('responseHeader');r=v.get('response')
    if type(h) is not dict or type(h.get('status')) is not int or h['status']!=0 or type(r) is not dict:return dict(admitted=False,reason='SCHEMA_NOT_READY')
    n=r.get('numFound');start=r.get('start');docs=r.get('docs')
    if type(n) is not int or n<0 or type(start) is not int or start!=0 or type(docs) is not list or len(docs)>50 or n<len(docs):return dict(admitted=False,reason='BOUNDS_NOT_READY')
    selected=[];seen=set();rows=[]
    for i,d in enumerate(docs):
        reason='NOT_OBJECT';identifier=None
        if type(d) is dict:
            identifier=d.get('identifier')
            if type(identifier) is not str or not SAFE.fullmatch(identifier):reason='UNSAFE_OR_AMBIGUOUS_IDENTIFIER'
            elif not title_hermes(d.get('title')):reason='TITLE_NOT_QUALIFIED'
            elif identifier in seen:reason='DUPLICATE_IDENTIFIER'
            else:
                seen.add(identifier)
                if len(selected)<3:selected.append(identifier);reason='SELECTED'
                else:reason='AFTER_FIRST_THREE'
        rows.append(dict(index=i,identifier=identifier,reason=reason,raw=d))
    return dict(admitted=True,reason='CATALOGUE_JSON_ONLY',numFound=n,start=start,echoed_parameters=h.get('params'),selected=selected,records=rows,all_fields_requested_not_guaranteed=True)
def strings(value):
    if value is None:return []
    if type(value) is str:return [value]
    if type(value) is list and all(type(x) is str for x in value):return value
    return None
def metadata(body,identifier):
    try:v=strict_json(body)
    except (ValueError,UnicodeError):return dict(admitted=False,reason='JSON_NOT_READY')
    if type(v) is not dict or errors(v):return dict(admitted=False,reason='OBJECT_OR_ERROR_NOT_READY')
    m=v.get('metadata');files=v.get('files')
    if type(m) is not dict or m.get('identifier')!=identifier or type(m.get('identifier')) is not str or type(files) is not list or any(type(f) is not dict for f in files):return dict(admitted=False,reason='METADATA_SCHEMA_OR_ID_NOT_READY')
    yr=strings(m.get('year'));date=strings(m.get('date'));vol=strings(m.get('volume'));desc=strings(m.get('description'));titles=strings(m.get('title'))
    years=[];year_unknown=False
    for name,values in [('year',yr),('date',date)]:
        if values is None:year_unknown=True;continue
        for x in values:
            match=re.fullmatch(r'\s*(\d{4})\s*',x) if name=='year' else re.match(r'^\s*(\d{4})(?:\b|[-/])',x)
            if match:years.append(match.group(1))
            else:year_unknown=True
    volumes=[];volume_unknown=vol is None
    for x in vol or []:
        y=x.strip().casefold()
        if y in ['8','viii']:volumes.append(8)
        elif re.fullmatch(r'\d+|[ivxlcdm]+',y):volumes.append(y)
        else:volume_unknown=True
    journal=bool(titles is not None and desc is not None and any(re.search(r'\b(?:Zeitschrift|Journal|Philologie)\b',x,re.I) for x in titles+desc))
    checks=dict(title_Hermes=bool(title_hermes(m.get('title'))),journal_descriptor=journal,explicit_year_1874=bool(years and not year_unknown and set(years)=={'1874'}),explicit_volume_8=bool(volumes and not volume_unknown and set(volumes)=={8}))
    pdfs=[]
    for i,f in enumerate(files):
        if (type(f.get('name')) is str and f['name'].lower().endswith('.pdf')) or (type(f.get('format')) is str and 'pdf' in f['format'].lower()):pdfs.append(dict(index=i,raw=f))
    return dict(admitted=True,reason='CONTAINER_METADATA_ONLY' if all(checks.values()) else 'LEAD_OR_UNKNOWN',identifier=identifier,checks=checks,raw_metadata=m,all_files=files,pdf_like_files=pdfs,physical_article_or_rule_verified=False)
