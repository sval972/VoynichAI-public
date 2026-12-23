from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E911_io as io
from pypdf import PdfReader
root=io.BASE+'/qualification';path='results/E910/v1/qualification/owned32.pdf'
assert io.sha(path)==io.read(io.REG)['bindings'][path]
r=PdfReader(io.local(path),strict=True);rows=[]
for i,page in enumerate(r.pages,1):
 rows.append(dict(PDF_page=i,MediaBox=[float(t)for t in page.mediabox],CropBox=[float(t)for t in page.cropbox],rotation=int(page.get('/Rotate',0)),UserUnit=float(page.get('/UserUnit',1))))
io.write(root+'/pypdf.json',dict(value=dict(page_count=len(rows),pages=rows,no_page_text_or_pixels=True),
 SYNTHETIC=True,unchanged_owned_fixture=path,fixture_SHA256=io.sha(path)))
assert len(rows)==32
print('Unchanged frozen owned32page fixture independently parsed; no actual book source.')
