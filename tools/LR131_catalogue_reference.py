"""Independent literal/string and first-selection implementation, no producer import."""
from urllib.parse import urlparse
def reference_classify(c):
    p=urlparse(c['url']);host=(p.hostname or '').lower();d=None
    for root in ['archive.org','catalog.hathitrust.org','d-nb.info']:
        parts=host.split('.');base=root.split('.')
        if len(parts)>=len(base) and parts[-len(base):]==base:d=root;break
    if p.scheme not in ['http','https'] or p.username is not None or p.password is not None:d=None
    if d is None:return {'domain':None,'status':'INELIGIBLE_DOMAIN','eligible':False}
    text=c['excerpt'].casefold();year=False
    for i in range(max(0,len(text)-3)):
        if text[i:i+4]=='1912' and (i==0 or not text[i-1].isdigit()) and (i+4==len(text) or not text[i+4].isdigit()):year=True
    if 'zwei stenographiesysteme' in text and 'mentz' in text and year and c['year_role']=='explicit_1912':s='EDITION_1912_LEAD'
    else:
        enough=all(text.find(t)>=0 for t in ['korrespondenzblatt','stenograph','landesamt','dresden'])
        if enough and year and c['year_role']=='explicit_1912':s='SERIAL_1912_LEAD'
        elif enough and c['year_role']=='series_range':s='SERIES_LEAD_ONLY'
        else:s='INELIGIBLE_MISSING_LITERAL_FIELDS'
    return {'domain':d,'status':s,'eligible':s in ['EDITION_1912_LEAD','SERIAL_1912_LEAD','SERIES_LEAD_ONLY']}
def reference_first(candidates):
    chosen=[]
    for i,c in enumerate(candidates):
        result=reference_classify(c)
        if result['eligible'] and all(reference_classify(candidates[j])['domain']!=result['domain'] for j in chosen):chosen.append(i)
    return chosen
