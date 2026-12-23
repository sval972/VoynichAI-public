from pathlib import Path,PurePosixPath
import tarfile,json,hashlib
from pypdf import PdfReader
root=Path.cwd();out=root/'data/processed/E109_source_reading';rows=[]
for name,p in [('bowern_2020','data/raw/L001_sources/ROOT_Bowern_Lindemann_2020_preprint.pdf'),('reddy_2011','data/raw/E080_sources/W11-1511.pdf')]:
 reader=PdfReader(p);pages=[dict(pdf_page=i+1,text=page.extract_text() or '') for i,page in enumerate(reader.pages)];target=out/(name+'_pages.json');target.write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8');rows.append(dict(source=p,target=target.relative_to(root).as_posix(),pages=len(pages),source_sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest(),target_sha256=hashlib.sha256(target.read_bytes()).hexdigest()));print(name,[(p['pdf_page'],len(p['text'])) for p in pages])
archive='data/raw/E069_sources/units_v1_source.payload';selected=[]
with tarfile.open(archive,'r:*') as tf:
 for m in tf.getmembers():
  path=PurePosixPath(m.name)
  if m.isfile() and path.suffix in ['.tex','.bib'] and 'anc' not in path.parts:
   assert not path.is_absolute() and '..' not in path.parts and m.size<2000000;data=tf.extractfile(m).read();dest=out/('units_'+path.name);assert not dest.exists();dest.write_bytes(data);selected.append(dict(member=m.name,size=m.size,target=dest.relative_to(root).as_posix(),sha256=hashlib.sha256(data).hexdigest()));print(m.name,m.size)
(root/'results/E109/v1/local_extractions.json').write_text(json.dumps(dict(pdfs=rows,archive=archive,archive_sha256=hashlib.sha256(Path(archive).read_bytes()).hexdigest(),selected=selected),indent=2),encoding='utf-8')
