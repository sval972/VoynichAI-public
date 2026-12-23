"""Separate implementation; imports no E781 producer, runner or report writer."""
import json,re,math
from urllib.parse import quote_plus
def expected_query():
    pairs=[('q','title:hermes AND year:1874 AND mediatype:texts')]
    for x in ('identifier','title','date','year','volume','creator','mediatype'):pairs.append(('fl[]',x))
    pairs.extend([('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')])
    return 'https://archive.org/advancedsearch.php?'+'&'.join(quote_plus(a)+'='+quote_plus(b) for a,b in pairs)
def decode(raw):
    def build(rows):
        keys=[x[0] for x in rows]
        if len(set(keys))!=len(keys):raise ValueError('duplicate')
        return dict(rows)
    def reject(x):raise ValueError(x)
    def numeric(token):
        value=float(token)
        if math.isinf(value) or math.isnan(value):raise ValueError('overflow')
        return value
    return json.JSONDecoder(object_pairs_hook=build,parse_constant=reject,parse_float=numeric).decode(raw.decode('utf-8'))
def admitted_http(r):
    if r.get('error') is not None or r.get('status')!=200 or r.get('url')!=r.get('resolved_url'):return False
    if r.get('content_type') not in ['text/json','application/json'] or str(r.get('content_encoding','identity')).casefold() not in ['','identity']:return False
    s=r.get('stream',{}) or {}
    return s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and s.get('declared_length_matches') is not False
def has_error(obj):return any(k in obj for k in ['error','errcode']) or ('success' in obj and obj['success'] is not True)
def texts(x):
    if x is None:return []
    if isinstance(x,str):return [x]
    if isinstance(x,list) and all(isinstance(t,str) for t in x):return x
    return None
def named(x):
    seq=texts(x)
    return seq is not None and any(re.search('(?i)\\bHermes\\b',t) is not None for t in seq)
def inspect_catalogue(raw):
    try:o=decode(raw)
    except (ValueError,UnicodeError):return {'admitted':False,'reason':'JSON_NOT_READY'}
    if not isinstance(o,dict) or has_error(o):return {'admitted':False,'reason':'OBJECT_OR_ERROR_NOT_READY'}
    hdr=o.get('responseHeader');result=o.get('response')
    if not isinstance(hdr,dict) or type(hdr.get('status'))!=int or hdr['status']!=0 or not isinstance(result,dict):return {'admitted':False,'reason':'SCHEMA_NOT_READY'}
    count=result.get('numFound');offset=result.get('start');records=result.get('docs')
    if type(count)!=int or count<0 or type(offset)!=int or offset!=0 or not isinstance(records,list) or len(records)>50 or count<len(records):return {'admitted':False,'reason':'BOUNDS_NOT_READY'}
    chosen=[];eligible_seen=[];out=[]
    for index,record in enumerate(records):
        identity=record.get('identifier') if isinstance(record,dict) else None
        if not isinstance(record,dict):label='NOT_OBJECT'
        elif not isinstance(identity,str) or re.fullmatch('[A-Za-z0-9._-]{1,100}',identity,flags=re.ASCII) is None:label='UNSAFE_OR_AMBIGUOUS_IDENTIFIER'
        elif not named(record.get('title')):label='TITLE_NOT_QUALIFIED'
        elif identity in eligible_seen:label='DUPLICATE_IDENTIFIER'
        else:
            eligible_seen.append(identity)
            if len(chosen)==3:label='AFTER_FIRST_THREE'
            else:chosen.append(identity);label='SELECTED'
        out.append({'index':index,'identifier':identity,'reason':label,'raw':record})
    return {'admitted':True,'reason':'CATALOGUE_JSON_ONLY','numFound':count,'start':offset,'echoed_parameters':hdr.get('params'),'selected':chosen,'records':out,'all_fields_requested_not_guaranteed':True}
def inspect_metadata(raw,identity):
    try:o=decode(raw)
    except (ValueError,UnicodeError):return {'admitted':False,'reason':'JSON_NOT_READY'}
    if not isinstance(o,dict) or has_error(o):return {'admitted':False,'reason':'OBJECT_OR_ERROR_NOT_READY'}
    m=o.get('metadata');fs=o.get('files')
    if not isinstance(m,dict) or not isinstance(m.get('identifier'),str) or m['identifier']!=identity or not isinstance(fs,list) or not all(isinstance(f,dict) for f in fs):return {'admitted':False,'reason':'METADATA_SCHEMA_OR_ID_NOT_READY'}
    years=[];unrecognized=False
    for key in ['year','date']:
        xs=texts(m.get(key))
        if xs is None:unrecognized=True;continue
        for t in xs:
            mt=re.fullmatch(r'\s*(\d{4})\s*',t) if key=='year' else re.match(r'^\s*(\d{4})(?:\b|[-/])',t)
            if mt is None:unrecognized=True
            else:years.append(mt[1])
    volume=texts(m.get('volume'));nums=[];bad=volume is None
    if volume is not None:
        for t in volume:
            v=t.strip().lower()
            if v in ('8','viii'):nums.append(8)
            elif re.fullmatch(r'\d+|[ivxlcdm]+',v):nums.append(v)
            else:bad=True
    title=texts(m.get('title'));description=texts(m.get('description'))
    descriptor=title is not None and description is not None and any(re.search(r'\b(Zeitschrift|Journal|Philologie)\b',s,re.I) for s in title+description)
    checks={'title_Hermes':bool(named(m.get('title'))),'journal_descriptor':bool(descriptor),'explicit_year_1874':bool(years and not unrecognized and all(y=='1874' for y in years)),'explicit_volume_8':bool(nums and not bad and all(v==8 for v in nums))}
    pdf=[]
    for i,f in enumerate(fs):
        n=f.get('name');fmt=f.get('format')
        if (isinstance(n,str) and n.lower().endswith('.pdf')) or (isinstance(fmt,str) and 'pdf' in fmt.lower()):pdf.append({'index':i,'raw':f})
    return {'admitted':True,'reason':'CONTAINER_METADATA_ONLY' if False not in checks.values() else 'LEAD_OR_UNKNOWN','identifier':identity,'checks':checks,'raw_metadata':m,'all_files':fs,'pdf_like_files':pdf,'physical_article_or_rule_verified':False}
