"""E787 producer predicates; no retrieval in this module."""
import re
from urllib.parse import urlencode
from tools.E781_contract import strict_json,errors,strings,FIELDS
QUERIES=['title:stenographiesystem* AND mediatype:texts','creator:mentz AND mediatype:texts','title:korrespondenzbl* AND date:1912 AND mediatype:texts']
def query_url(i):
    if type(i) is not int or not 0<=i<3:raise ValueError('query index')
    return 'https://archive.org/advancedsearch.php?'+urlencode([('q',QUERIES[i])]+[('fl[]',f) for f in FIELDS]+[('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')])
def title_lead(value):
    values=strings(value)
    if values is None:return False
    return any('stenographiesystem' in x.casefold() or ('stenograph' in x.casefold() and 'mittelalter' in x.casefold()) or ('korrespondenzbl' in x.casefold() and 'stenograph' in x.casefold()) for x in values)
def catalogue(body):
    try:v=strict_json(body)
    except (ValueError,UnicodeError):return dict(admitted=False,reason='JSON_NOT_READY')
    if type(v) is not dict or errors(v):return dict(admitted=False,reason='OBJECT_OR_ERROR_NOT_READY')
    h=v.get('responseHeader');r=v.get('response')
    if type(h) is not dict or type(h.get('status')) is not int or h['status']!=0 or type(r) is not dict:return dict(admitted=False,reason='SCHEMA_NOT_READY')
    n=r.get('numFound');s=r.get('start');docs=r.get('docs')
    if type(n) is not int or n<0 or type(s) is not int or s!=0 or type(docs) is not list or len(docs)>50 or n<len(docs):return dict(admitted=False,reason='BOUNDS_NOT_READY')
    return dict(admitted=True,reason='CATALOGUE_JSON_ONLY',numFound=n,start=s,echoed_parameters=h.get('params'),docs=docs)
def choose(slots):
    if type(slots) is not list or len(slots)!=3:raise ValueError('three slots')
    rows=[];chosen=[];seen=set()
    for qi,slot in enumerate(slots):
        if not slot.get('admitted'):continue
        for ri,d in enumerate(slot['docs']):
            identity=d.get('identifier') if type(d) is dict else None
            if type(d) is not dict:reason='NOT_OBJECT'
            elif type(identity) is not str or not re.fullmatch(r'[A-Za-z0-9._-]{1,100}',identity,re.ASCII):reason='UNSAFE_OR_AMBIGUOUS_IDENTIFIER'
            elif not title_lead(d.get('title')):reason='TITLE_NOT_QUALIFIED'
            elif identity in seen:reason='DUPLICATE_IDENTIFIER'
            else:
                seen.add(identity)
                if len(chosen)<3:chosen.append(identity);reason='SELECTED'
                else:reason='AFTER_FIRST_THREE'
            rows.append(dict(query_index=qi,index=ri,identifier=identity,reason=reason,raw=d))
    return dict(selected=chosen,records=rows)
def target(m):
    titles=strings(m.get('title'));creators=strings(m.get('creator'))
    title=[] if titles is None else [x.casefold() for x in titles]
    creator=[] if creators is None else creators
    years=[];unknown=False
    for key in ['year','date']:
        if key not in m:continue
        v=m[key];values=v if type(v) is list else [v]
        if not values:unknown=True
        for x in values:
            if key=='year' and type(x) is int and 1000<=x<=9999:years.append(str(x));continue
            mt=(re.fullmatch(r'[0-9]{4}',x) if key=='year' else re.match(r'^([0-9]{4})(?:\b|[-/])',x)) if type(x) is str else None
            if mt:years.append(mt.group(0) if key=='year' else mt.group(1))
            else:unknown=True
    explicit=bool(years and not unknown and set(years)=={'1912'})
    work=any(all(t in x for t in ['zwei','stenographiesystem','mittelalter']) for x in title)
    mentz=any(re.search(r'\bMentz\b',x,re.I) for x in creator)
    serial=any('korrespondenzbl' in x and 'stenograph' in x for x in title)
    location=[]
    for key in ['creator','publisher','description']:
        a=strings(m.get(key))
        if a is not None:location.extend(a)
    dresden=any('dresden' in x.casefold() for x in location)
    checks=dict(work_title=work,creator_Mentz=mentz,explicit_year_1912=explicit,serial_title=serial,Dresden_literal=dresden,year_values=years,year_unknown=unknown)
    reason='WORK_METADATA_ONLY' if work and mentz and explicit else ('DRESDEN_SERIAL_CONTAINER_METADATA_ONLY' if serial and explicit and dresden else 'LEAD_OR_UNKNOWN')
    return reason,checks
def metadata(body,identity):
    try:v=strict_json(body)
    except (ValueError,UnicodeError):return dict(admitted=False,reason='JSON_NOT_READY')
    if type(v) is not dict or errors(v):return dict(admitted=False,reason='OBJECT_OR_ERROR_NOT_READY')
    m=v.get('metadata');files=v.get('files')
    if type(m) is not dict or type(m.get('identifier')) is not str or m['identifier']!=identity or type(files) is not list or any(type(f) is not dict for f in files):return dict(admitted=False,reason='METADATA_SCHEMA_OR_ID_NOT_READY')
    reason,checks=target(m)
    pdfs=[dict(index=i,raw=f) for i,f in enumerate(files) if (type(f.get('name')) is str and f['name'].casefold().endswith('.pdf')) or (type(f.get('format')) is str and 'pdf' in f['format'].casefold())]
    return dict(admitted=True,reason=reason,identifier=identity,checks=checks,raw_metadata=m,all_files=files,pdf_like_files=pdfs,physical_article_or_rule_verified=False)
