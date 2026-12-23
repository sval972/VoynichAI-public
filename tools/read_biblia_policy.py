from pathlib import Path
import json,hashlib
from pypdf import PdfReader
root=Path.cwd();out=root/'data/processed/E099_source_reading';out.mkdir(parents=True,exist_ok=True)
p=root/'data/raw/E099_sources/hal_document.response';r=PdfReader(p)
rows=[]
for i,page in enumerate(r.pages,1):
 s=page.extract_text();q=out/f'page_{i:02}.txt';q.write_text(s,encoding='utf-8');rows.append(dict(page=i,path=q.relative_to(root).as_posix(),sha256=hashlib.sha256(q.read_bytes()).hexdigest()))
(out/'pages.json').write_text(json.dumps(dict(source=p.relative_to(root).as_posix(),source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),pages=rows),indent=2),encoding='utf-8')
print('PAGES',len(rows))
for row in rows:
 print('\nPAGE',row['page']);print((root/row['path']).read_text(encoding='utf-8'))
