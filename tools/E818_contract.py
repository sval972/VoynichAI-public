"""Literal table records only; no glyph recognition or historical semantics."""
def image(r):
    if type(r)!=dict or type(r.get('PDF_page'))!=int or r['PDF_page']!=98 or r.get('path')!='results/E815/v1/render/pages/page-098.png':raise ValueError('image identity')
    h=r.get('sha256');v=r.get('pixels')
    if type(h)!=str or len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise ValueError('digest')
    if type(v)!=list or len(v)!=2 or any(type(x)!=int or x<=0 for x in v):raise ValueError('shape')
    return True
def table(cells):
    if type(cells)!=list or len(cells)!=77:raise ValueError('77cells')
    for i,x in enumerate(cells):
        if type(x)!=dict or type(x.get('column'))!=int or type(x.get('row'))!=int or (x['column'],x['row'])!=(i//11,i%11):raise ValueError('order/type')
        label=x.get('literal');confidence=x.get('confidence');unknown=x.get('uncertainties')
        if confidence not in ['HIGH','MEDIUM','LOW','UNREADABLE'] or type(unknown)!=list or any(type(v)!=str or not v for v in unknown):raise ValueError('uncertainty schema')
        if confidence=='UNREADABLE':
            if label is not None or not unknown:raise ValueError('unreadable')
        elif type(label)!=str or not 0<len(label)<=256:raise ValueError('literal')
        if confidence!='HIGH' and not unknown:raise ValueError('weak record without reason')
    counts={k:sum(x['confidence']==k for x in cells) for k in ['HIGH','MEDIUM','LOW','UNREADABLE']}
    return dict(P1='TABLE77_HIGH_LITERAL_RECORDS' if counts['HIGH']==77 else 'TABLE_RECORDED_WITH_UNCERTAINTY',confidence_counts=counts)
def observation(o,r):
    image(r)
    if type(o)!=dict or any(type(o.get(k))!=type(r[k]) or o.get(k)!=r[k] for k in r) or o.get('known_development_repeat') is not True:raise ValueError('observation identity')
    if o.get('view_status') not in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED']:raise ValueError('status')
    for k in ['observations','inferences','unknowns','transcription_conventions']:
        if type(o.get(k))!=list or any(type(x)!=str for x in o[k]):raise ValueError('prose')
    if o['view_status']=='COMPLETE':return table(o['table_cells'])
    if o.get('table_cells')!=[]:raise ValueError('guesses after incomplete view')
    return dict(P1='NO_TABLE_READING',confidence_counts={})
