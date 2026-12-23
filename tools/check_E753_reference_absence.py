"""Stronger conservative reference-absence check on the four frozen pages."""
from pathlib import Path
from datetime import datetime,timezone
import json,html,re,hashlib
root=Path(__file__).resolve().parents[1]
summary=json.loads((root/'results/E753/v1/acquisition_summary.json').read_text())
checked=[]
for name in summary['page_freezes']:
    page=json.loads((root/name).read_text(encoding='utf-8'))
    raw=(root/page['source']).read_bytes();text=raw.decode('utf-8')
    assert hashlib.sha256(raw).hexdigest()==page['source_sha256']
    plain=html.unescape(re.sub(r'<[^>]*>','',text)).lower()
    # Substring checks avoid any reliance on boundaries lost between HTML cells.
    assert all(marker not in plain for marker in ['cnt','schmitz','nb'])
    checked.append(dict(source=page['source'],sha256=page['source_sha256'],
                        citation_name_substrings_absent=['CNT','Schmitz','NB']))
result=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,
            pages=checked,scope='Conservative necessary-condition absence, not a general HTML/lexicon parser',
            new_source_reads_or_requests=False,producer_imports=False)
with (root/'results/E753/v1/reference_absence_check.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(dict(pages_checked=len(checked),all_complete=True)))
