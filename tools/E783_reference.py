import re
from urllib.parse import quote_plus
from tools.E781_reference import texts,named
def expected_query(index):
    if type(index)!=int or index not in (0,1):raise ValueError('index')
    q=('title:hermes AND volume:8 AND mediatype:texts','title:hermes AND date:1873 AND mediatype:texts')[index]
    p=[('q',q)]+[('fl[]',x) for x in ['identifier','title','date','year','volume','creator','mediatype']]+[('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')]
    return 'https://archive.org/advancedsearch.php?'+'&'.join(quote_plus(k)+'='+quote_plus(v) for k,v in p)
def target_evidence(d):
    def entries(k):
        x=d.get(k)
        if x is None:return []
        return x if isinstance(x,list) else [x]
    def volume(x):
        if type(x)==int:return x==8
        return isinstance(x,str) and x.strip().casefold() in ('8','viii')
    def year(x):
        if type(x)==int:return x==1873 or x==1874
        return isinstance(x,str) and re.fullmatch(r'\s*(1873|1874)\s*',x) is not None
    def date(x):return isinstance(x,str) and re.match(r'^\s*(1873|1874)(?:\b|[-/])',x) is not None
    for field,predicate in [('volume',volume),('year',year),('date',date)]:
        xs=entries(field)
        if len(xs)>0 and all(predicate(x) for x in xs):return True
    return False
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
            elif not target_evidence(d):why='TARGET_VOLUME_YEAR_NOT_QUALIFIED'
            elif identifier in eligible:why='DUPLICATE_IDENTIFIER'
            else:
                eligible.append(identifier)
                if len(chosen)>=3:why='AFTER_FIRST_THREE'
                else:chosen.append(identifier);why='SELECTED'
            rows.append(dict(query=q,index=record['index'],identifier=identifier,reason=why,raw=d))
    return dict(selected=chosen,ledger=rows,legacy_catalogue_first3_diagnostic_unused=True)
