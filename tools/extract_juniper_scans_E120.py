from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from pypdf import PdfReader
p=Path('data/raw/E120_sources/ibn_baytar_v3.pdf');r=PdfReader(p);print('pages',len(r.pages));out=Path('results/E120/v1/scans');out.mkdir();rows=[]
for index in [0,116]:
 page=r.pages[index];images=list(page.images);print(index,len(images))
 assert len(images)==1
 path=out/f'pdf_page_{index+1:03d}.png';images[0].image.save(path);rows.append(dict(pdf_page_index=index,pdf_page_number=index+1,image_count=1,path=path.as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),dimensions=images[0].image.size))
Path('results/E120/v1/scan_extraction.json').write_text(json.dumps(dict(source=p.as_posix(),source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),page_count=len(r.pages),pages=rows),indent=2),encoding='utf-8')
