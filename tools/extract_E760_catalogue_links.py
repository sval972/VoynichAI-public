from pathlib import Path
from datetime import datetime,timezone
import json,re,hashlib,html
root=Path(__file__).resolve().parents[1]
rec=json.loads((root/'results/E760/v1/admission/entity_receipt.json').read_text())
inv=json.loads((root/'results/E760/v1/admission/inert_inventory.json').read_text())
assert inv['identity_qualified']
b=(root/rec['body_path']).read_bytes();assert hashlib.sha256(b).hexdigest()==rec['sha256']
t=b.decode('utf-8',errors='strict');rows=[]
for m in re.finditer(r'<a\b[^>]*>.*?</a>',t,re.I|re.S):
    raw=m[0];h=re.search(r'\bhref=[\"\']([^\"\']+)',raw,re.I)
    if not h:continue
    label=' '.join(html.unescape(re.sub('<[^>]*>',' ',raw)).split())
    if any(w in (label+' '+h[1]).casefold() for w in ['manuscript','medieval','western','bodleian','catalogue']):
        rows.append(dict(span=list(m.span()),href=html.unescape(h[1]),label=label,raw_tag=raw))
r=dict(utc=datetime.now(timezone.utc).isoformat(),source=rec['body_path'],sha256=rec['sha256'],rows=rows,
       character_spans=True,source_execution=False,network_requests=0)
with (root/'results/E760/v1/catalogue_link_evidence.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(rows,indent=2))
