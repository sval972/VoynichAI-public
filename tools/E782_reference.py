import re
from urllib.parse import quote_plus
from tools.E781_reference import texts,named
def expected_query(index):
    if type(index)!=int or index not in (0,1):raise ValueError('index')
    q=('title:hermes AND date:1874 AND mediatype:texts','title:hermes AND title:philologie AND mediatype:texts')[index]
    p=[('q',q)]+[('fl[]',x) for x in ['identifier','title','date','year','volume','creator','mediatype']]+[('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')]
    return 'https://archive.org/advancedsearch.php?'+'&'.join(quote_plus(k)+'='+quote_plus(v) for k,v in p)
def date_qualifies(d):
    found=False
    for key in ('year','date'):
        seq=texts(d.get(key))
        if seq is None:return False
        for s in seq:
            pattern=r'\s*(\d{4})\s*' if key=='year' else r'^\s*(\d{4})(?:\b|[-/])'
            match=re.fullmatch(pattern,s) if key=='year' else re.match(pattern,s)
            if match is None or match[1]!='1874':return False
            found=True
    return found
def select_records(slots):
    if len(slots)!=2:raise ValueError('slots')
    chosen=[];eligible=[];rows=[]
    for q,slot in enumerate(slots):
        if not slot.get('admitted',False):continue
        for record in slot['records']:
            d=record['raw'];identifier=d.get('identifier') if isinstance(d,dict) else None
            if not isinstance(d,dict):why='NOT_OBJECT'
            elif not isinstance(identifier,str) or re.fullmatch(r'[A-Za-z0-9._-]{1,100}',identifier,re.ASCII) is None:why='UNSAFE_OR_AMBIGUOUS_IDENTIFIER'
            elif not named(d.get('title')):why='TITLE_NOT_QUALIFIED'
            elif not date_qualifies(d):why='YEAR_UNKNOWN_OR_CONFLICTING'
            elif identifier in eligible:why='DUPLICATE_IDENTIFIER'
            else:
                eligible.append(identifier)
                if len(chosen)>=3:why='AFTER_FIRST_THREE'
                else:chosen.append(identifier);why='SELECTED'
            rows.append(dict(query=q,index=record['index'],identifier=identifier,reason=why,raw=d))
    return dict(selected=chosen,ledger=rows,legacy_catalogue_first3_diagnostic_unused=True)
