from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys,re,html
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.inert_html_document import decode_document,parse_inert,DocumentNotReady
def load(p):return json.loads((root/p).read_text())
assert load('results/E759/v1/metadata01_entity_audit.json')['entity_admitted']
rec=load('results/E759/v1/metadata01_receipt.json');b=(root/rec['body_path']).read_bytes();assert hashlib.sha256(b).hexdigest()==rec['sha256']
r=dict(utc=datetime.now(timezone.utc).isoformat(),source=rec['body_path'],source_sha256=rec['sha256'],source_execution=False)
try:
    decoded=decode_document(b,rec['declared_charset']);parsed=parse_inert(decoded['text'])
    match=re.search(r'<title\b[^>]*>(.*?)</title>',decoded['text'],re.I|re.S)
    title=' '.join(html.unescape(match[1]).split()) if match else ''
    identity=all(term in title.casefold() for term in ['special and historic collections','corpus christi college oxford'])
    r.update(decode_ready=True,identity_qualified=identity,title=title,decoded=decoded,derived=parsed,
             challenge_or_identity_failure=not identity)
except DocumentNotReady as exc:r.update(decode_ready=False,identity_qualified=False,error=str(exc))
with (root/'results/E759/v1/metadata01_inert_inventory.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2,ensure_ascii=False);f.write('\n')
print(json.dumps(dict(decode_ready=r['decode_ready'],identity_qualified=r['identity_qualified'],title=r.get('title'),error=r.get('error'))))
if r['identity_qualified']:
    print(json.dumps(parsed['links'],ensure_ascii=False,indent=2))
