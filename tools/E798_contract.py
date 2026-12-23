import re,json
from urllib.parse import urlencode
from tools.E790_contract import http_gate,stop_gate,CAP
from tools.E781_contract import strict_json
QS=['title:catalogus AND title:latinorum AND creator:bandini AND mediatype:texts','title:catalogus AND title:mediceae AND title:latinorum AND mediatype:texts']
FIELDS=['identifier','title','creator','volume','date','year','mediatype','description']
def safe_id(v):return type(v) is str and v not in ('.','..') and re.fullmatch('[A-Za-z0-9._-]{1,100}',v,re.ASCII) is not None
def strings(x):return [x] if type(x) is str else x if type(x) is list and all(type(s) is str for s in x) else [] if x is None else None
def query_url(i):
    if type(i) is not int or i not in (0,1):raise ValueError('query index')
    return 'https://archive.org/advancedsearch.php?'+urlencode([('q',QS[i])]+[('fl[]',f) for f in FIELDS]+[('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')])
def metadata_url(v):
    if not safe_id(v):raise ValueError('identifier')
    return 'https://archive.org/metadata/'+v
def latin_title(d):return type(d) is dict and any('catalogus' in s.casefold() and 'latinorum' in s.casefold() and any(x in s.casefold() for x in ['mediceae','laurentianae']) for s in strings(d.get('title')) or [])
def volumes(d):
    hints=[];unknown=[]
    for field in ['volume','title','description']:
        values=strings(d.get(field))
        if values is None:unknown.append(field);continue
        for i,s in enumerate(values):
            if field=='volume' and re.fullmatch(r'[0-9]+|[ivxlcdm]+',s.strip().casefold()):hints.append(dict(field=field,value_index=i,kind='BARE_VOLUME',literal=s,token=s.strip().casefold()))
            for m in re.finditer(r'\b(?:tomus|volume|vol)[.\s]*([0-9]+|[ivxlcdm]+)\b',s,re.I):hints.append(dict(field=field,value_index=i,kind='NAMED_VOLUME',literal=m[0],token=m[1].casefold(),start=m.start(),end=m.end()))
    return dict(two_hint=any(h['token'] in ['2','ii'] for h in hints),explicit_other_hints=[h for h in hints if h['token'] not in ['2','ii']],hints=hints,unknown_typed_fields=unknown,volume_missing_or_empty=not strings(d.get('volume')))
def catalogue(v):
    bad=dict(P2='CATALOGUE_NOT_READY',P3='NOT_READY',records=[])
    if type(v) is not dict or any(k in v for k in ['error','errcode']) or ('success' in v and v['success'] is not True):return bad
    h=v.get('responseHeader');r=v.get('response')
    if type(h) is not dict or type(h.get('status')) is not int or h['status']!=0 or type(r) is not dict:return bad
    n=r.get('numFound');start=r.get('start');docs=r.get('docs')
    if type(n) is not int or n<0 or type(start) is not int or start!=0 or type(docs) is not list or len(docs)>50 or n<len(docs):return bad
    rows=[]
    for i,d in enumerate(docs):
        identity=d.get('identifier') if type(d) is dict else None;hint=volumes(d) if type(d) is dict else None;eligible=safe_id(identity) and latin_title(d)
        rows.append(dict(index=i,identifier=identity,eligible=bool(eligible),volume=hint,raw=d))
    return dict(P2='CATALOGUE_SCHEMA_ONLY',P3='HOLDING_ROWS_ONLY',numFound=n,start=start,echoed_parameters=h.get('params'),records=rows,complete_catalogue_claimed=False)
def select(slots):
    if type(slots) is not list or len(slots)!=2:raise ValueError('two catalogue slots')
    rows=[]
    for qi,s in enumerate(slots):
        for r in s.get('records',[]):rows.append(dict(query_index=qi,**r))
    ready=all(s.get('P2')=='CATALOGUE_SCHEMA_ONLY' for s in slots);chosen=[];indices=[]
    if ready:
        order=sorted([i for i,r in enumerate(rows) if r['eligible']],key=lambda i:not rows[i]['volume']['two_hint'])
        for i in order:
            if rows[i]['identifier'] not in chosen:chosen.append(rows[i]['identifier']);indices.append(i)
            if len(chosen)==2:break
    return dict(catalogue_pair_ready=ready,selected_identifiers=chosen,selected_pool_row_indices=indices,records=rows,duplicates_preserved=True,independent_witnesses=False)
def metadata(v,identity):
    if type(v) is not dict or any(k in v for k in ['error','errcode']) or ('success' in v and v['success'] is not True):return dict(P2='HOLDING_METADATA_NOT_READY',P3='NOT_READY')
    m=v.get('metadata');files=v.get('files')
    if type(m) is not dict or type(m.get('identifier')) is not str or m['identifier']!=identity or type(files) is not list or len(files)>50000 or any(type(f) is not dict for f in files):return dict(P2='HOLDING_METADATA_NOT_READY',P3='NOT_READY')
    hint=volumes(m);title=latin_title(m);author=any('bandini' in s.casefold() for s in (strings(m.get('creator')) or [])+(strings(m.get('title')) or []));pdfs=[]
    for i,f in enumerate(files):
        if type(f.get('name')) is str and f['name'].casefold().endswith('.pdf') or type(f.get('format')) is str and 'pdf' in f['format'].casefold():pdfs.append(dict(index=i,source_JSON_pointer='/files/'+str(i),raw=f))
    checks=dict(latin_catalogue_title=title,Bandini_cue=author,explicit_two=hint['two_hint'],no_explicit_other_volumes=not hint['explicit_other_hints'],pdf_like_files=bool(pdfs))
    return dict(P2='HOLDING_METADATA_ONLY',P3='VOLUME2_PDF_METADATA_LEAD_ONLY' if all(checks.values()) else 'NOT_READY_OR_UNKNOWN',identifier=identity,checks=checks,volume=hint,raw_metadata=m,all_files=files,pdf_like_files=pdfs,access_flags={k:v[k] for k in ['is_dark','is_restricted'] if k in v},file_access_or_rights_verified=False,physical_folio_or_rule_verified=False)
def analyze(i,r,b,u,identity=None):
    if not http_gate(r,u):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
    if len(b)>CAP:return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=strict_json(b)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='STRICT_JSON_NOT_READY')
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**(catalogue(v) if i<2 else metadata(v,identity)))
def reading_payload(ledger):
    t=json.dumps(ledger,ensure_ascii=True,separators=(',',':'))
    return (t,None) if len(t)<=200000 else (None,'READING_BOUND_EXCEEDED')
