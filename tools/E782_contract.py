import re
from urllib.parse import urlencode
from tools.E781_contract import FIELDS,SAFE,title_hermes,strings
QUERIES=['title:hermes AND date:1874 AND mediatype:texts','title:hermes AND title:philologie AND mediatype:texts']
def query_url(index):
    if type(index) is not int or index not in [0,1]:raise ValueError('query index')
    pairs=[('q',QUERIES[index])]+[('fl[]',f) for f in FIELDS]+[('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')]
    return 'https://archive.org/advancedsearch.php?'+urlencode(pairs)
def year1874(record):
    values=[]
    for name in ['year','date']:
        seq=strings(record.get(name))
        if seq is None:return False
        for x in seq:
            match=re.fullmatch(r'\s*(\d{4})\s*',x) if name=='year' else re.match(r'^\s*(\d{4})(?:\b|[-/])',x)
            if match is None:return False
            values.append(match[1])
    return bool(values and set(values)=={'1874'})
def choose(analyses):
    if len(analyses)!=2:raise ValueError('exactly two query slots')
    selected=[];seen=set();ledger=[]
    for query,analysis in enumerate(analyses):
        if not analysis.get('admitted'):continue
        for row in analysis['records']:
            d=row['raw'];identity=d.get('identifier') if type(d) is dict else None
            if type(d) is not dict:reason='NOT_OBJECT'
            elif type(identity) is not str or not SAFE.fullmatch(identity):reason='UNSAFE_OR_AMBIGUOUS_IDENTIFIER'
            elif not title_hermes(d.get('title')):reason='TITLE_NOT_QUALIFIED'
            elif not year1874(d):reason='YEAR_UNKNOWN_OR_CONFLICTING'
            elif identity in seen:reason='DUPLICATE_IDENTIFIER'
            else:
                seen.add(identity)
                if len(selected)<3:selected.append(identity);reason='SELECTED'
                else:reason='AFTER_FIRST_THREE'
            ledger.append(dict(query=query,index=row['index'],identifier=identity,reason=reason,raw=d))
    return dict(selected=selected,ledger=ledger,legacy_catalogue_first3_diagnostic_unused=True)
