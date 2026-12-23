import json,re
from urllib.parse import quote_plus
from tools.E790_reference import accepted_http,reference_stop
from tools.E781_reference import decode
QUERIES=('title:catalogus AND title:latinorum AND creator:bandini AND mediatype:texts','title:catalogus AND title:mediceae AND title:latinorum AND mediatype:texts')
def valid_id(x):return isinstance(x,str) and 1<=len(x)<=100 and x not in ['.','..'] and all(c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-' for c in x)
def texts(x):
    if x is None:return []
    if isinstance(x,str):return [x]
    if isinstance(x,list) and all(isinstance(t,str) for t in x):return x
    return None
def url_query(i):
    if type(i)!=int or i not in [0,1]:raise ValueError('query index')
    pairs=[('q',QUERIES[i])]+[('fl[]',k) for k in ['identifier','title','creator','volume','date','year','mediatype','description']]+[('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')]
    return 'https://archive.org/advancedsearch.php?'+'&'.join(quote_plus(k)+'='+quote_plus(v) for k,v in pairs)
def url_metadata(x):
    if not valid_id(x):raise ValueError('identifier')
    return 'https://archive.org/metadata/'+x
def title(d):
    if not isinstance(d,dict):return False
    for t in texts(d.get('title')) or []:
        s=t.casefold()
        if 'catalogus' in s and 'latinorum' in s and ('mediceae' in s or 'laurentianae' in s):return True
    return False
def volume(d):
    hs=[];unknown=[]
    for key in ('volume','title','description'):
        vs=texts(d.get(key))
        if vs is None:unknown.append(key);continue
        for i,s in enumerate(vs):
            stripped=s.strip().casefold()
            if key=='volume' and re.fullmatch('(?:[0-9]+|[ivxlcdm]+)',stripped):hs.append(dict(field=key,value_index=i,kind='BARE_VOLUME',literal=s,token=stripped))
            matches=re.finditer(r'\b(tomus|volume|vol)[.\s]*([0-9]+|[ivxlcdm]+)\b',s,flags=re.IGNORECASE)
            for m in matches:hs.append(dict(field=key,value_index=i,kind='NAMED_VOLUME',literal=m.group(0),token=m.group(2).casefold(),start=m.start(),end=m.end()))
    return dict(two_hint=any(h['token'] in ('2','ii') for h in hs),explicit_other_hints=[h for h in hs if h['token'] not in ('2','ii')],hints=hs,unknown_typed_fields=unknown,volume_missing_or_empty=not texts(d.get('volume')))
def catalogue(v):
    bad=dict(P2='CATALOGUE_NOT_READY',P3='NOT_READY',records=[])
    if not isinstance(v,dict) or 'error' in v or 'errcode' in v or ('success' in v and v['success'] is not True):return bad
    header=v.get('responseHeader');response=v.get('response')
    if not isinstance(header,dict) or type(header.get('status'))!=int or header['status']!=0 or not isinstance(response,dict):return bad
    n=response.get('numFound');start=response.get('start');docs=response.get('docs')
    if type(n)!=int or n<0 or type(start)!=int or start!=0 or not isinstance(docs,list) or len(docs)>50 or n<len(docs):return bad
    rows=[]
    for i,d in enumerate(docs):
        ident=d.get('identifier') if isinstance(d,dict) else None
        rows.append(dict(index=i,identifier=ident,eligible=bool(valid_id(ident) and title(d)),volume=volume(d) if isinstance(d,dict) else None,raw=d))
    return dict(P2='CATALOGUE_SCHEMA_ONLY',P3='HOLDING_ROWS_ONLY',numFound=n,start=start,echoed_parameters=header.get('params'),records=rows,complete_catalogue_claimed=False)
def choose(slots):
    if not isinstance(slots,list) or len(slots)!=2:raise ValueError('two slots')
    rows=[dict(query_index=i,**r) for i,s in enumerate(slots) for r in s.get('records',[])];ready=all(s.get('P2')=='CATALOGUE_SCHEMA_ONLY' for s in slots);ids=[];indices=[]
    if ready:
        eligible=[i for i,r in enumerate(rows) if r['eligible']];ordered=[i for i in eligible if rows[i]['volume']['two_hint']]+[i for i in eligible if not rows[i]['volume']['two_hint']]
        for i in ordered:
            if rows[i]['identifier'] not in ids:ids.append(rows[i]['identifier']);indices.append(i)
            if len(ids)==2:break
    return dict(catalogue_pair_ready=ready,selected_identifiers=ids,selected_pool_row_indices=indices,records=rows,duplicates_preserved=True,independent_witnesses=False)
def metadata(v,ident):
    if not isinstance(v,dict) or 'error' in v or 'errcode' in v or ('success' in v and v['success'] is not True):return dict(P2='HOLDING_METADATA_NOT_READY',P3='NOT_READY')
    m=v.get('metadata');fs=v.get('files')
    if not isinstance(m,dict) or not isinstance(m.get('identifier'),str) or m['identifier']!=ident or not isinstance(fs,list) or len(fs)>50000 or any(not isinstance(f,dict) for f in fs):return dict(P2='HOLDING_METADATA_NOT_READY',P3='NOT_READY')
    hint=volume(m);author=any(s.casefold().find('bandini')>=0 for s in (texts(m.get('creator')) or [])+(texts(m.get('title')) or []));pdfs=[]
    for i,f in enumerate(fs):
        name=f.get('name');fmt=f.get('format')
        if isinstance(name,str) and name.casefold().endswith('.pdf') or isinstance(fmt,str) and 'pdf' in fmt.casefold():pdfs.append(dict(index=i,source_JSON_pointer='/files/'+str(i),raw=f))
    checks=dict(latin_catalogue_title=title(m),Bandini_cue=author,explicit_two=hint['two_hint'],no_explicit_other_volumes=len(hint['explicit_other_hints'])==0,pdf_like_files=len(pdfs)>0)
    return dict(P2='HOLDING_METADATA_ONLY',P3='VOLUME2_PDF_METADATA_LEAD_ONLY' if all(checks.values()) else 'NOT_READY_OR_UNKNOWN',identifier=ident,checks=checks,volume=hint,raw_metadata=m,all_files=fs,pdf_like_files=pdfs,access_flags={k:v[k] for k in ['is_dark','is_restricted'] if k in v},file_access_or_rights_verified=False,physical_folio_or_rule_verified=False)
def inspect(i,r,b,u,ident=None):
    if not accepted_http(r,u):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
    if len(b)>2097152:return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=decode(b)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='STRICT_JSON_NOT_READY')
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**(catalogue(v) if i<2 else metadata(v,ident)))
def payload(ledger):
    value=json.dumps(ledger,ensure_ascii=True,separators=(',',':'))
    if len(value)>200000:return None,'READING_BOUND_EXCEEDED'
    return value,None
