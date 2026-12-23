from pathlib import Path
from pypdf import PdfReader
import json,hashlib
out=Path('data/processed/E080_source_reading');assert not out.exists();out.mkdir(parents=True);rows=[]
paths=list(Path('data/raw/E080_sources').glob('*.pdf'))+[Path('data/raw/L001_sources/HK_Q16-1006.pdf')]
for p in paths:
 reader=PdfReader(p);pages=[dict(pdf_page=i+1,text=page.extract_text() or '') for i,page in enumerate(reader.pages)];q=out/(p.stem+'_pages.json');q.write_text(json.dumps(pages,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');rows.append(dict(source=p.as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),pages=len(pages),derivative=q.as_posix(),derivative_sha256=hashlib.sha256(q.read_bytes()).hexdigest()))
Path('data/metadata/E080_source_derivatives.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8');print(rows)
