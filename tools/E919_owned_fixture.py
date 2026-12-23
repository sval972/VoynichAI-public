from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
mode,path,*args=sys.argv[1:];assert io.local(path).is_relative_to(R/(io.BASE+'/qualification'))
if mode=='make':
 from pypdf import PdfWriter
 count,rotation=map(int,args);w=PdfWriter()
 for n in range(count):
  page=w.add_blank_page(width=100,height=120)
  if rotation:page.rotate(rotation)
 with io.local(path).open('xb')as f:w.write(f)
elif mode=='png':
 from tools.E911_contract import png
 dest,width,height=args;assert io.local(dest).is_relative_to(R/(io.BASE+'/qualification'))
 try:record=png(path,[int(width),int(height)]);ready=True
 except(ValueError,OSError):record=None;ready=False
 io.write(dest,dict(ready=ready,record=record))
else:raise ValueError('mode')
