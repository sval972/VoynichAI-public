from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
p='literature/notes/LR115/02_primary_sources.json';s=json.loads((root/p).read_text())['result'];i=s.index('4 ) Christian Johnen')
excerpt=s[i:i+600]
assert all(x in excerpt for x in ['Geschichte der Stenographie','1911','248','247-263']),excerpt
r=dict(utc=datetime.now(timezone.utc).isoformat(),source=p,source_sha256=hashlib.sha256((root/p).read_bytes()).hexdigest(),start=i,end=i+len(excerpt),literal=excerpt,
 scope='Retained citation check only, not original1911 book or new rules',new_requests=0,source_text_changed=False)
with (root/'results/LR121/v1/next_citation_check.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(source=p,literal=excerpt)))
