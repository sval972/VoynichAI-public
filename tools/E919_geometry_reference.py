import re
from decimal import Decimal,ROUND_CEILING
from tools.E908_reference import probe
def plan(text):
 n=probe(text)
 if not 4<=n<=64:raise ValueError('count')
 number=r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)';rows=[];size=0
 for page in range(1,5):
  prefix=r'^Page\s+'+str(page)+r'\s+'
  turns=re.findall(prefix+r'rot:\s+(-?\d+)\s*$',text,re.M)
  boxes=re.findall(prefix+r'MediaBox:\s+('+number+r')\s+('+number+r')\s+('+number+r')\s+('+number+r')\s*$',text,re.M)
  if len(turns)!=1 or turns[0]!='0'or len(boxes)!=1:raise ValueError('unique geometry')
  b=[Decimal(x)for x in boxes[0]]
  if b[0]!=0 or b[1]!=0 or b[2]<=0 or b[3]<=0:raise ValueError('origin')
  px=[int((v*2).to_integral_value(rounding=ROUND_CEILING))for v in b[2:]]
  if min(px)<=0 or max(px)>4096 or px[0]*px[1]>6000000:raise ValueError('frame cap')
  size+=px[0]*px[1]*3;rows.append(dict(PDF_page=page,MediaBox=[float(v)for v in b],pixels=px))
 if size>41943040:raise ValueError('RGB cap')
 return dict(page_count=n,pages=rows,DPI=144,aggregate_RGB_bytes=size)
def agree(a,b):
 if a['page_count']!=b['page_count']or a['DPI']!=b['DPI']or a['aggregate_RGB_bytes']!=b['aggregate_RGB_bytes']:return False
 for x,y in zip(a['pages'],b['pages']):
  if x['PDF_page']!=y['PDF_page']or x['pixels']!=y['pixels']:return False
  if any(abs(Decimal(str(s))-Decimal(str(t)))>Decimal('0.0051')for s,t in zip(x['MediaBox'],y['MediaBox'])):return False
 return True
