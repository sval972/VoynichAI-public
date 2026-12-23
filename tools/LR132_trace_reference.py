from urllib.parse import urlparse
def classify_reference(c,excluded):
    p=urlparse(c['url']);h=(p.hostname or '').lower();d=None
    if p.scheme in ['http','https'] and p.username is None and p.password is None:
        for root in ['digital.slub-dresden.de','zdb-katalog.de','books.google.com']:
            a=h.split('.');b=root.split('.')
            if len(a)>=len(b) and a[-len(b):]==b:d=root;break
    if c['url'] in excluded:s='EXCLUDED_CLOSED_URL'
    elif d is None:s='INELIGIBLE_PLATFORM'
    else:
        t=c['title'].casefold();v=c['excerpt'].casefold();year=False
        for i in range(max(0,len(v)-3)):
            if v[i:i+4]=='1912' and (i==0 or not v[i-1].isdigit()) and (i+4==len(v) or not v[i+4].isdigit()):year=True
        if t.find('korrespondenzblatt')>=0 and (v.find('dresden')>=0 or v.find('stenograph')>=0):s='SERIAL_SERIES_LEAD_ONLY'
        elif t.find('stenographiesysteme')>=0 and v.find('mentz')>=0 and year:s='EDITION_1912_LEAD_ONLY'
        else:s='INELIGIBLE_TITLE_OR_FIELDS'
    return dict(domain=d,status=s,eligible=s in ['SERIAL_SERIES_LEAD_ONLY','EDITION_1912_LEAD_ONLY'])
def first_reference(candidates,excluded):
    chosen=[]
    for i,c in enumerate(candidates):
        d=classify_reference(c,excluded)
        if d['eligible'] and not any(classify_reference(candidates[j],excluded)['domain']==d['domain'] for j in chosen):chosen.append(i)
    return chosen
def link_reference(links):
    indices=[]
    for i,l in enumerate(links):
        if l['target_work_confirmed'] is True and l['kind'] in ('digital_viewer','manifest','PDF','volume_1912') and urlparse(l['url']).scheme in ('http','https'):indices.append(i)
    return min(indices) if indices else None
