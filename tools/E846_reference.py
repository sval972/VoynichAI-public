import re,math
from tools.E839_reference_v3 import pixels
from tools import E846_io as io
def pdfinfo(text,pages):
 if type(pages)is not list or pages!=[31,32] or any(type(x)is not int for x in pages):raise ValueError('fixed schedule')
 count=re.search(r'^Pages:\s+(\d+)\s*$',text,re.M);encrypted=re.search(r'^Encrypted:\s+(.+)$',text,re.M)
 if not count or int(count[1])!=37 or not encrypted or encrypted[1].strip()!='no':raise ValueError('container')
 rows=[]
 for page in pages:
  size=re.findall(r'^Page\s+'+str(page)+r'\s+size:\s+([\d.]+)\s+x\s+([\d.]+)\s+pts(?:\s+.*)?$',text,re.M)
  rotation=re.findall(r'^Page\s+'+str(page)+r'\s+rot:\s+(-?\d+)\s*$',text,re.M)
  if len(size)!=1 or len(rotation)!=1:raise ValueError('unsupported page geometry output')
  w,h=map(float,size[0]);r=int(rotation[0]);rows.append(dict(PDF_page=page,width=w,height=h,rotation=r,unit=1,pixels=pixels(w,h,r,1)))
 rgb=sum(math.prod(x['pixels'])*3 for x in rows)
 if rgb>32*1024**2:raise ValueError('RGB cap')
 return dict(page_count=37,pages=rows,aggregate_RGB_bytes=rgb,DPI=144,fixed_PDF_pages=pages,no_text_extraction=True)
def observation(o,r,keys):
 from tools.E839_reference_v3 import observation as previous
 io.scalar(o)
 return previous(o,r) and isinstance(o.get('public_native_or_model_examples'),list) and all(isinstance(x,str) for x in o['public_native_or_model_examples']) and all(x.get('basis') in ('DIRECT_PROSE','LABELLED_DIAGRAM','DISPLAYED_EQUATION') and x['role'] in keys+['GENERATION_RULE','OTHER'] for x in o['visible_literals'])
