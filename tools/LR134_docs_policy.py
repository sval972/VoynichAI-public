from urllib.parse import urlsplit
def purposes(c):
    p=urlsplit(c['url']);host=(p.hostname or '').lower()
    if p.scheme not in ['http','https'] or p.username is not None or p.password is not None:return []
    if not((host=='archive.org' and p.path.startswith('/developers/')) or host=='help.archive.org'):return []
    title=c['title'].casefold();excerpt=c['excerpt'].casefold()
    if not any(w in title+' '+excerpt for w in ['api','developer','documentation']):return []
    homepage=p.path in ['/developers/','/developers/index.html'];result=[]
    if 'search' in title or (homepage and 'search' in excerpt):result.append('search')
    if 'metadata' in title or (not homepage and 'metadata api' in excerpt):result.append('metadata')
    return result
def first(candidates):
    selected=[];covered=set()
    for i,c in enumerate(candidates):
        use=set(purposes(c))-covered
        if use:selected.append(i);covered.update(use)
    return selected
def validate(calls):
    if not calls or calls[0]['kind']!='search' or len(calls)>3 or sum(c['kind']=='search' for c in calls)!=1:raise ValueError('Closed doc call count/order')
    if set(calls[0]['args'])!={'search_query','response_length'} or len(calls[0]['args']['search_query'])!=1:raise ValueError('One docs query')
    seen=set()
    for c in calls[1:]:
        a=c['args']
        if c['kind']!='record' or set(a)!={'open','response_length'} or len(a['open'])!=1 or set(a['open'][0])!={'ref_id'}:raise ValueError('Doc open only')
        url=a['open'][0]['ref_id']
        if url in seen:raise ValueError('No repeated doc')
        seen.add(url)
    return True
