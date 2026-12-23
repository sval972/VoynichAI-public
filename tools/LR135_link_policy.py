import json
def purposes(label):
    s=' '.join(label.casefold().split());out=[]
    if 'search' in s and ('api' in s or 'documentation' in s):out.append('search')
    if 'metadata' in s and 'write' not in s and 'modify' not in s and ('read' in s or s in ['metadata api','metadata apis']):out.append('metadata')
    return out
def first_links(links):
    chosen=[];covered=set();seen=set()
    for i,l in enumerate(links):
        key=json.dumps(l['args'],sort_keys=True)
        missing=set(purposes(l['label']))-covered
        if missing and l['documentation_link']:
            covered.update(missing)
            if key not in seen:chosen.append(i);seen.add(key)
    return chosen
def validate(calls,links,portal_admitted,initial):
    if not calls or len(calls)>3 or calls[0]['kind']!='portal' or calls[0]['args']!=initial:raise ValueError('Exact portal and atmost2children')
    indices=first_links(links) if portal_admitted else []
    if [c['link_index'] for c in calls[1:]]!=indices:raise ValueError('First two purpose links only, failedparent stops')
    for c in calls[1:]:
        if c['kind']!='child' or c['args']!=links[c['link_index']]['args']:raise ValueError('Literal child pointer mismatch')
        a=c['args'];keys=set(a)-{'response_length'}
        if keys not in [{'open'},{'click'}] or 'response_length' not in a:raise ValueError('One open or click')
        key=next(iter(keys))
        if len(a[key])!=1:raise ValueError('Single child target')
    return True
