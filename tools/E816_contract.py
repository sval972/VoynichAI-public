"""Strict frozen selection and evidence-record gates; not historical semantics."""
PAGES=[5,6,7,8]+list(range(98,106))
def selection(rows):
    if type(rows)!=list or len(rows)!=12:raise ValueError('twelve rows')
    for row,i in zip(rows,PAGES):
        if type(row.get('PDF_page'))!=int or row['PDF_page']!=i or row.get('path')!=f'results/E815/v1/render/pages/page-{i:03}.png':raise ValueError('identity/order')
        h=row.get('sha256');v=row.get('pixels')
        if type(h)!=str or len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise ValueError('digest')
        if type(v)!=list or len(v)!=2 or any(type(x)!=int or x<=0 for x in v):raise ValueError('dimensions')
    return True
def annotation(o,r):
    if type(o)!=dict or any(type(o.get(k))!=type(r[k]) or o.get(k)!=r[k] for k in ['PDF_page','path','sha256','pixels']):return False
    if o.get('view_status') not in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED'] or o.get('prior_rendered_unviewed') is not True:return False
    if type(o.get('section_id'))!=str or not o['section_id']:return False
    for k in ['printed_page_labels','observations','inferences','unknowns']:
        if type(o.get(k))!=list or any(type(v)!=str for v in o[k]):return False
    a=o.get('visible_literals')
    return type(a)==list and all(type(t)==dict and type(t.get('text'))==str and bool(t['text']) and type(t.get('role'))==str and bool(t['role']) and t.get('confidence') in ['HIGH','MEDIUM','LOW'] for t in a)
def sequence(rows,intents,obs,stop):
    selection(rows)
    if not 1<=len(obs)<=12 or len(obs)!=len(intents):raise ValueError('pending/count')
    for j,o in enumerate(obs):
        v=intents[j]
        if not annotation(o,rows[j]) or any(v.get(k)!=rows[j][k] for k in rows[j]):raise ValueError('record')
        if v['utc']>o['utc'] or (j and obs[j-1]['utc']>v['utc']):raise ValueError('order')
        if j<len(obs)-1 and o['view_status']!='COMPLETE':raise ValueError('post-stop')
    if obs[-1]['view_status']=='COMPLETE':
        if len(obs)!=12 or stop is not None:raise ValueError('unfinished')
        return 'FIXED_WINDOW_READING_ONLY'
    if type(stop)!=dict or stop.get('reason')!='INCOMPLETE_NO_RETRY' or type(stop.get('last_PDF_page'))!=int or stop['last_PDF_page']!=obs[-1]['PDF_page'] or stop['utc']<obs[-1]['utc']:raise ValueError('stop')
    return 'PARTIAL'
def readiness(obs,decision):
    c=decision['candidate']
    if c is None:return 'NOT_READY'
    if type(c)!=dict or type(c.get('section_id'))!=str or c['section_id']=='UNKNOWN' or not c['section_id']:raise ValueError('section')
    for k in ['input','operation','output','restrictions']:
        if type(c.get(k))!=str or not c[k].strip():raise ValueError('missing operation')
    if c.get('complete_rule_high_attested') is not True or c.get('linked_example_high_attested') is not True:raise ValueError('unsupported semantics')
    for key,role in [('rule_refs','INSTRUCTION'),('example_refs','WORKED_EXAMPLE')]:
        refs=c.get(key)
        if type(refs)!=list or not refs:raise ValueError('missing references')
        for ref in refs:
            if type(ref)!=dict or type(ref.get('PDF_page'))!=int or type(ref.get('literal_index'))!=int:raise ValueError('reference type')
            found=[o for o in obs if o['PDF_page']==ref['PDF_page']]
            if len(found)!=1:raise ValueError('unobserved')
            o=found[0];j=ref['literal_index']
            if o['view_status']!='COMPLETE' or o['section_id']!=c['section_id'] or not 0<=j<len(o['visible_literals']):raise ValueError('section/index')
            t=o['visible_literals'][j]
            if t['role']!=role or t['confidence']!='HIGH':raise ValueError('weak evidence')
    return 'CANDIDATE_FOR_SEPARATE_EXECUTABLE_TEST'
