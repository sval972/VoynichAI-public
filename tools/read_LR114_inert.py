"""Read only the three already acquired documentation entities, inertly."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.inert_html_document import decode_document,parse_inert,DocumentNotReady
acq=json.loads((root/'results/LR114/v1/acquisition_freeze.json').read_text())
audit=json.loads((root/'results/LR114/v1/acquisition_audit.json').read_text());assert audit['acquisition_gate']=='PASS'
out=root/'literature/notes/LR114';out.mkdir(parents=True,exist_ok=False)
rows=[]
for i,r in enumerate(acq['records'],1):
    body=(root/r['body_path']).read_bytes();assert hashlib.sha256(body).hexdigest()==r['sha256']
    result=dict(utc=datetime.now(timezone.utc).isoformat(),url=r['url'],source=r['body_path'],sha256=r['sha256'])
    try:
        decoded=decode_document(body,r['declared_charset']);derived=parse_inert(decoded['text'])
        result.update(decode_ready=True,decoded=decoded,derived=derived)
    except DocumentNotReady as exc:result.update(decode_ready=False,error=str(exc))
    name=f'literature/notes/LR114/{i:02d}_document.json'
    with (root/name).open('x',encoding='utf-8') as f:json.dump(result,f,indent=2,ensure_ascii=False);f.write('\n')
    rows.append(dict(path=name,sha256=hashlib.sha256((root/name).read_bytes()).hexdigest(),decode_ready=result['decode_ready']))
    print(json.dumps(dict(document=i,decode_ready=result['decode_ready'],encoding=result.get('decoded',{}).get('encoding'),error=result.get('error')),ensure_ascii=False))
    if result['decode_ready']:print(''.join(result['derived']['text_nodes']))
with (root/'data/metadata/LR114_document_read_freeze.json').open('x',encoding='utf-8') as f:
    json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_annotation=True,documents=rows,no_linked_reads=True),f,indent=2);f.write('\n')
