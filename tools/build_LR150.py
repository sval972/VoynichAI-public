"""Exact query/host/author/title derivative, with prospective freeze preflight."""
from pathlib import Path
import re
R=Path(__file__).resolve().parents[1]
for name in ['LR148_io.py','LR148_policy.py','LR148_reference.py','prepare_LR148.py','qualify_LR148.py','audit_LR148.py','freeze_LR148_evidence.py']:
 s=(R/'tools'/name).read_text().replace('LR148','LR150').replace('WILLIS_SEARCH','MENTZ_CATALOGUE_SEARCH')
 s=s.replace('"John Willis" "Art of Stenographie" "1602"','"Zwei Stenographiesysteme" Mentz site:catalog.hathitrust.org').replace('"John Willis" "Stenographie" digitized','"Zwei Stenographiesysteme" Mentz site:d-nb.info')
 s=s.replace("'stenograph'","'stenographiesystem'").replace("'willis'","'mentz'").replace('The Art of Stenographie','Zwei Stenographiesysteme').replace('John Willis, 1602. Digitized book.','Arthur Mentz, 1912. Work catalogue record.').replace('John Willis,1602. Digitized book.','Arthur Mentz,1912. Work catalogue record.')
 s=s.replace('archive.org','catalog.hathitrust.org')
 if name=='LR148_policy.py':s=re.sub(r'^HOSTS=.*$',"HOSTS=['catalog.hathitrust.org','d-nb.info']",s,flags=re.M)
 if name=='LR148_reference.py':
  s=re.sub(r"p.hostname in \([^\n]+?\) and port", "p.hostname in ('catalog.hathitrust.org','d-nb.info') and port",s)
 if name=='qualify_LR148.py':
  at=s.index("for path in R.glob")
  extra="""from tools.LR150_preflight import validate
reg={'utc':'2026-10-19T00:00:01+00:00'}
g1=dict(script='tools/register_LR150.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-10-19T00:00:00+00:00',finished_utc='2026-10-19T00:00:02+00:00')
g2=dict(script='tools/qualify_LR150.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-10-19T00:00:03+00:00',finished_utc='2026-10-19T00:00:04+00:00')
assert validate(reg,g1,g2);cases.append('prospective-clean')
for name,idx,key,value in [('oldscript',0,'script','old.py'),('qscript',1,'script','old.py'),('failed',0,'worker_returncode',1),('bool',1,'worker_returncode',False),('event',0,'storage_events',[154]),('stop',1,'stop_reason','STOP'),('chronology',1,'started_utc','2026-10-18T00:00:00+00:00'),('naive',0,'started_utc','2026-10-19T00:00:00')]:
 gs=copy.deepcopy([g1,g2]);gs[idx][key]=value
 try:validate(reg,*gs)
 except (AssertionError,TypeError,ValueError,KeyError):pass
 else:raise AssertionError(name)
 cases.append('prospective-'+name)
"""
  s=s[:at]+extra+s[at:]
 (R/'tools'/name.replace('LR148','LR150')).open('xb').write(s.encode())
