"""Independent matrix and confidence record checks, not an independent reader."""
import re
from collections import Counter
def image(x):
    if not isinstance(x,dict) or type(x.get('PDF_page')) is not int or x['PDF_page']!=98:raise ValueError('page')
    if x.get('path')!='results/E815/v1/render/pages/page-098.png':raise ValueError('path')
    if not isinstance(x.get('sha256'),str) or re.fullmatch('[0-9a-f]{64}',x['sha256']) is None:raise ValueError('hash')
    p=x.get('pixels')
    if not isinstance(p,list) or len(p)!=2 or any(type(y) is not int or y<1 for y in p):raise ValueError('pixels')
    return True
def table(values):
    if not isinstance(values,list) or len(values)!=77:raise ValueError('matrix')
    expected=[(a,b) for a in range(7) for b in range(11)]
    for x,(a,b) in zip(values,expected):
        if not isinstance(x,dict) or type(x.get('column')) is not int or type(x.get('row')) is not int:raise ValueError('indices')
        if x['column']!=a or x['row']!=b:raise ValueError('matrix order')
        c=x.get('confidence');u=x.get('uncertainties');t=x.get('literal')
        if c not in ('HIGH','MEDIUM','LOW','UNREADABLE') or not isinstance(u,list) or any(not isinstance(y,str) or y=='' for y in u):raise ValueError('confidence')
        if c=='UNREADABLE':
            if t is not None or len(u)==0:raise ValueError('unread')
        else:
            if not isinstance(t,str) or len(t)<1 or len(t)>256:raise ValueError('text')
        if c!='HIGH' and len(u)==0:raise ValueError('missing uncertainty')
    counter=Counter(x['confidence'] for x in values);counts={k:counter[k] for k in ('HIGH','MEDIUM','LOW','UNREADABLE')}
    return dict(P1='TABLE77_HIGH_LITERAL_RECORDS' if all(x['confidence']=='HIGH' for x in values) else 'TABLE_RECORDED_WITH_UNCERTAINTY',confidence_counts=counts)
def observation(x,r):
    image(r)
    if not isinstance(x,dict):raise ValueError('record')
    for k in r:
        if k not in x or type(x[k]) is not type(r[k]) or x[k]!=r[k]:raise ValueError('binding')
    if x.get('known_development_repeat') is not True or x.get('view_status') not in ('COMPLETE','PARTIAL','UNREADABLE','TRUNCATED'):raise ValueError('view')
    for k in ('observations','inferences','unknowns','transcription_conventions'):
        if not isinstance(x.get(k),list) or any(not isinstance(y,str) for y in x[k]):raise ValueError('text list')
    if x['view_status']!='COMPLETE':
        if x.get('table_cells')!=[]:raise ValueError('unsupported content')
        return {'P1':'NO_TABLE_READING','confidence_counts':{}}
    return table(x['table_cells'])
