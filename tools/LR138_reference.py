"""Independent URL/title/first-root predicates; no producer imports."""
from urllib.parse import urlparse
def reference(c):
    if not isinstance(c,dict) or any(not isinstance(c.get(k),str) or len(c[k])==0 for k in ['title','excerpt','url']):return dict(domain=None,role=None,eligible=False,status='INELIGIBLE_FIELDS')
    try:p=urlparse(c['url']);host=(p.hostname or '').lower()
    except ValueError:return dict(domain=None,role=None,eligible=False,status='INELIGIBLE_URL')
    root=None
    for suffix in ['bmlonline.it','unifi.it']:
        left=host.split('.');right=suffix.split('.')
        if len(left)>=len(right) and left[-len(right):]==right:root=suffix;break
    if p.scheme not in ['http','https'] or p.username is not None or p.password is not None or root is None:return dict(domain=root,role=None,eligible=False,status='INELIGIBLE_URL')
    title=c['title'].casefold();joined=(c['title']+' '+c['excerpt']).casefold()
    locator=False
    for x in ['xxx 29','xxx.29','30.29','30. 29','30,29','30, 29']:
        if title.find(x)>=0:locator=True
    accepted=locator and any(joined.find(x)>=0 for x in ['notaria','notoria'])
    return dict(domain=root,role='FLORENTINE_LEAD' if accepted else None,eligible=accepted,status='LOCATOR_METADATA_LEAD_ONLY' if accepted else 'INELIGIBLE_TITLE_OR_TREATISE')
def reference_first(cs):
    selected=[]
    for i,c in enumerate(cs):
        value=reference(c)
        if value['eligible'] and not any(reference(cs[j])['domain']==value['domain'] for j in selected):selected.append(i)
    return selected
