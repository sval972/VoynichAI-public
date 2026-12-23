from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E910_io as io
from pypdf import PdfWriter,PdfReader
root=io.BASE+'/qualification';dest=root+'/owned32.pdf'
w=PdfWriter()
for i in range(32):w.add_blank_page(width=100,height=140)
with io.local(dest).open('xb')as f:w.write(f)
r=PdfReader(io.local(dest),strict=True);rows=[]
for i,page in enumerate(r.pages,1):
 rows.append(dict(PDF_page=i,MediaBox=[float(t)for t in page.mediabox],CropBox=[float(t)for t in page.cropbox],rotation=int(page.get('/Rotate',0)),UserUnit=float(page.get('/UserUnit',1))))
io.write(root+'/pypdf.json',dict(value=dict(page_count=len(rows),pages=rows,no_page_text_or_pixels=True),SYNTHETIC=True))
assert len(rows)==32
print('Owned32page blank fixture and actual pypdf geometry written; no book source.')
