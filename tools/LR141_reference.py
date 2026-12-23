"""Independent exact-host/title/first-two implementation; no producer import."""
from urllib.parse import urlparse
def reference(c):
    if not isinstance(c,dict) or any(not isinstance(c.get(k),str) or not c[k] for k in ['title','excerpt','url']):return dict(domain=None,role=None,eligible=False,status='INELIGIBLE_FIELDS')
    try:p=urlparse(c['url']);h=(p.hostname or '').lower()
    except ValueError:return dict(domain=None,role=None,eligible=False,status='INELIGIBLE_URL')
    domain=h if h in ['oclc.org','www.oclc.org','help.oclc.org'] else None
    if p.scheme not in ['https','http'] or p.username is not None or p.password is not None or domain is None:return dict(domain=domain,role=None,eligible=False,status='INELIGIBLE_URL')
    title=c['title'].casefold();text=(c['title']+' '+c['excerpt']).casefold()
    accepted=title.find('contentdm')>=0 and any(title.find(x)>=0 for x in ['api','web service','webservice','dmgetcollectionlist']) and any(text.find(x)>=0 for x in ['api','web service','dmgetcollectionlist'])
    return dict(domain=domain,role='PROVIDER_DOCUMENTATION_LEAD' if accepted else None,eligible=accepted,status='DOCUMENTATION_LEAD_ONLY' if accepted else 'INELIGIBLE_TITLE_OR_CONTEXT')
def reference_first(cs):
    out=[]
    for i,c in enumerate(cs):
        if reference(c)['eligible'] and all(c['url']!=cs[j]['url'] for j in out) and len(out)<2:out.append(i)
    return out
