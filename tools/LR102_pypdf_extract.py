from pathlib import Path
from datetime import datetime,timezone
import sys,json,inspect
import pypdf
from pypdf import PdfReader
root=Path.cwd().resolve();source=(root/sys.argv[1]).resolve();out=(root/sys.argv[2]).resolve()
assert source.is_relative_to(root) and out.is_relative_to(root) and out.is_dir()
reader=PdfReader(source);assert len(reader.pages)==41
records=[]
for i,page in enumerate(reader.pages,1):
    text=page.extract_text(extraction_mode='layout');assert isinstance(text,str)
    path=out/f'page_{i:03d}.txt';assert not path.exists();path.write_bytes(text.encode('utf8'))
    records.append(dict(PDF_page_one_based=i,path=path.relative_to(root).as_posix(),lines=len(text.splitlines()),nonempty_lines=sum(bool(x.strip()) for x in text.splitlines())))
receipt=dict(utc=datetime.now(timezone.utc).isoformat(),pypdf_version=pypdf.__version__,PDF_pages=len(reader.pages),metadata={str(k):str(v) for k,v in dict(reader.metadata or {}).items()},extract_text_signature=str(inspect.signature(reader.pages[0].extract_text)),mode='layout',pages=records,not_visual_fidelity_or_read_claim=True)
(out/'pypdf_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
