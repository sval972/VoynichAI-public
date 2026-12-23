"""Deterministic source-guided pilot selection; image readability cannot replace cases."""
from hashlib import sha256
KNOWN=('KNOWN_CHARACTERS_BLOCKED_AT_START','KNOWN_CHARACTERS_DEAD_END')
def event_id(row):
    x=row['left_reference']['input_row'];return x['page']+'|'+x['locus_id']+'|'+str(x['token_index'])
def rank(row):return sha256(('E255-v1|'+event_id(row)).encode('utf-8')).hexdigest()
def select(rows,pages):
    if len(set(pages))!=len(pages):raise ValueError('duplicate page')
    ids=[event_id(r) for r in rows]
    if len(ids)!=len(set(ids)):raise ValueError('duplicate occurrence')
    result=[]
    for page in pages:
        failures=[r for r in rows if r['left_reference']['input_row']['page']==page and r['diagnoses']['v2']['category'] in KNOWN]
        if not failures:result.append(dict(page=page,failure_id=None,control_id=None));continue
        chosen=min(failures,key=lambda r:(rank(r),r['left_reference']['input_row']['locus_id'],r['token_index']));x=chosen['left_reference']['input_row'];controls=[r for r in rows if r['left_reference']['input_row']['page']==page and r['left_reference']['input_row']['locus_id']==x['locus_id'] and r['diagnoses']['v2']['category']=='SUPPORTED'];control=min(controls,key=lambda r:(abs(r['token_index']-chosen['token_index']),r['token_index'])) if controls else None
        result.append(dict(page=page,failure_id=event_id(chosen),control_id=None if control is None else event_id(control)))
    return result
