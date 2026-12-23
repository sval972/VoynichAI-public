"""Strict catalogue normalization; source metadata is not botanical truth."""
import json,re,math
from tools.E905_seed import CAP,FIELDS
def pairs(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError('duplicate key')
        d[k]=v
    return d
def reject(v):raise ValueError('nonfinite')
def scalars(v):
    if isinstance(v,str) and any(0xd800<=ord(c)<=0xdfff for c in v):raise ValueError('surrogate')
    if isinstance(v,float) and not math.isfinite(v):raise ValueError('nonfinite float')
    if isinstance(v,dict):
        for k,x in v.items():scalars(k);scalars(x)
    elif isinstance(v,list):
        for x in v:scalars(x)
def texts(v):
    a=[v]if type(v)is str else v
    return a if type(a)is list and len(a)<=10 and all(type(x)is str and len(x)<=512 for x in a) and sum(map(len,a))<=2048 else None
def bounded(v):
    return v if len(json.dumps(v,ensure_ascii=True,allow_nan=False,separators=(',',':')))<=4096 else {'omitted':'FULL_FIELD_LIMIT_RAW_PRESERVED'}
def normalize(raw):
    if type(raw)is not bytes or len(raw)>CAP:raise ValueError('cap/type')
    x=json.loads(raw.decode('utf8'),object_pairs_hook=pairs,parse_constant=reject);scalars(x)
    if type(x)is not dict:raise ValueError('root')
    h=x.get('responseHeader');r=x.get('response')
    if type(h)is not dict or type(h.get('status'))is not int or h['status']!=0 or type(r)is not dict:raise ValueError('status')
    n=r.get('numFound');start=r.get('start');docs=r.get('docs')
    if type(n)is not int or n<0 or type(start)is not int or start!=0 or type(docs)is not list or len(docs)>10 or n<len(docs):raise ValueError('schema')
    rows=[];seen=[];selected=None
    for i,v in enumerate(docs):
        if type(v)is not dict:rows.append(dict(index=i,identifier=None,reason='NOT_OBJECT',metadata=None));continue
        ident=v.get('identifier');year=v.get('year');tt=texts(v.get('title'));cc=texts(v.get('creator'))
        yy=year if type(year)is int else int(year)if type(year)is str and re.fullmatch('[0-9]{4}',year)else None
        if type(ident)is not str or re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,99}',ident)is None:reason='UNSAFE_IDENTIFIER'
        elif v.get('mediatype')!='texts':reason='MEDIATYPE_NOT_TEXTS'
        elif yy is None or not 1700<=yy<=1900:reason='YEAR_NOT_EXPLICIT_1700_1900'
        elif tt is None or not any(re.search(r'\bamerican\s+medicinal\s+plants\b',t,re.I)for t in tt):reason='TITLE_NOT_QUALIFIED'
        elif cc is None or not any(re.search(r'\bMillspaugh\b',t,re.I)for t in cc):reason='CREATOR_NOT_QUALIFIED'
        elif ident in seen:reason='DUPLICATE_IDENTIFIER'
        else:
            seen.append(ident);reason='SELECTED'if selected is None else 'ELIGIBLE_NOT_SELECTED'
            if selected is None:selected=ident
        rows.append(dict(index=i,identifier=ident if type(ident)is str and len(ident)<=100 else None,
            reason=reason,metadata={k:bounded(v.get(k))for k in FIELDS if k!='identifier'}))
    return dict(numFound_source_assertion=n,start=0,records=rows,selected_identifier=selected,
        eligible_unique_identifiers=len(seen),echoed_parameters=bounded(h.get('params')),
        stage='CANDIDATE_IDENTIFIER_ONLY',source_independence_edition_labels_and_model_overlap='UNKNOWN')
