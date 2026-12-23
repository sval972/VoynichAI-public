from pathlib import Path
import re
R=Path(__file__).resolve().parents[1]
for name in ['LR150_io.py','LR150_policy.py','LR150_reference.py','prepare_LR150.py','qualify_LR150.py','audit_LR150.py','freeze_LR150_evidence.py','LR150_preflight.py','freeze_LR150_code.py']:
 s=(R/'tools'/name).read_text().replace('LR150','LR152').replace('MENTZ_CATALOGUE_SEARCH','RECENT_PRIMARY_SEARCH')
 s=s.replace('"Zwei Stenographiesysteme" Mentz site:catalog.hathitrust.org','"Voynich manuscript" "2026" research mechanism').replace('"Zwei Stenographiesysteme" Mentz site:d-nb.info','"Voynich manuscript" "2025" cipher')
 s=s.replace('catalog.hathitrust.org','arxiv.org').replace('Zwei Stenographiesysteme','Voynich manuscript: a new mechanism study').replace('Arthur Mentz, 1912. Work catalogue record.','Original author, 2026. Testable mechanism research record.').replace('Arthur Mentz,1912. Work catalogue record.','Original author,2026. Testable mechanism research record.')
 s=s.replace('PRIMARY_CATALOGUE_SEARCH_LEAD_ONLY','PRIMARY_RESEARCH_SEARCH_LEAD_ONLY').replace('OPERATIVE_RULES_NOT_READY','MECHANISM_OR_NATIVE_TEST_NOT_READY')
 if name=='LR150_policy.py':
  s='import re\n'+s
  s=re.sub(r'^HOSTS=.*$',"HOSTS=['arxiv.org','tandfonline.com','www.tandfonline.com','zenodo.org','osf.io','aclanthology.org','journals.plos.org','doi.org']",s,flags=re.M)
  start=s.index('def decide(c):');end=s.index('\ndef parse(s):',start)
  s=s[:start]+'''def decide(c):
 if type(c) is not dict or any(type(c.get(k)) is not str or not c[k] for k in ['title','url','excerpt']):return False
 text=(c['title']+' '+c['url']+' '+c['excerpt']).casefold()
 known=any(k.casefold() in text for k in ['2608.17096','10.1080/01611194.2025.2566408','2010.14697','W11-1511','Q16-1006']) or ('greshko' in text and 'naibbe' in text)
 return host(c['url']) is not None and 'voynich' in c['title'].casefold() and re.search(r'\\b202[56]\\b',text) is not None and not known
''' +s[end:]
 elif name=='LR150_reference.py':
  s='import re\n'+s
  s=re.sub(r"p.hostname in \([^\n]+?\) and port", "p.hostname in ('arxiv.org','tandfonline.com','www.tandfonline.com','zenodo.org','osf.io','aclanthology.org','journals.plos.org','doi.org') and port",s)
  start=s.index('def eligible(c):');end=s.index('\ndef parse(s):',start)
  s=s[:start]+'''def eligible(c):
 if not isinstance(c,dict):return False
 if any(not isinstance(c.get(k),str) or len(c[k])==0 for k in ('title','url','excerpt')):return False
 body=' '.join(c[k] for k in ('url','title','excerpt')).lower()
 if any(body.find(x.lower())>=0 for x in ('2608.17096','10.1080/01611194.2025.2566408','2010.14697','W11-1511','Q16-1006')):return False
 if 'greshko' in body and 'naibbe' in body:return False
 return primary(c['url']) and 'voynich' in c['title'].lower() and bool(re.search(r'\\b(?:2025|2026)\\b',body))
''' +s[end:]
 elif name=='qualify_LR150.py':
  at=s.index("sep='\\n")
  extra="""for field,value in [('excerpt','Original author, 2024.'),('excerpt','No publication date.'),('url','https://arxiv.org/abs/2608.17096v2'),('url','https://arxiv.org/abs/2010.14697'),('url','https://doi.org/10.1080/01611194.2025.2566408'),('url','https://aclanthology.org/W11-1511/'),('url','https://aclanthology.org/Q16-1006/'),('excerpt','Greshko Naibbe 2025 mechanism')]:
 c={**base,field:value};assert p.decide(c)==q.eligible(c)==False;cases.append('known-or-year-'+str(len(cases)))
for year in ['2025','2026']:
 c={**base,'excerpt':'Original research '+year};assert p.decide(c)==q.eligible(c)==True;cases.append('year-'+year)
"""
  s=s[:at]+extra+s[at:]
 (R/'tools'/name.replace('LR150','LR152')).open('xb').write(s.encode())
print('LR152 new queries/hosts/year/known-work filters written; no source use.')
