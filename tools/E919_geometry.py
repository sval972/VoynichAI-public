import math
def plan(value):
 if type(value)is not dict or type(value.get('page_count'))is not int or not 4<=value['page_count']<=64:raise ValueError('page count')
 if type(value.get('pages'))is not list or len(value['pages'])!=4:raise ValueError('pages')
 rows=[]
 for n,p in enumerate(value['pages'],1):
  b=p['MediaBox']
  if type(p['PDF_page'])is not int or p['PDF_page']!=n or type(b)is not list or len(b)!=4 or any(type(x)not in [int,float]or not math.isfinite(x)for x in b):raise ValueError('schema')
  if b[:2]!=[0,0]or b[2]<=0 or b[3]<=0 or p['rotation']!=0 or type(p['rotation'])is not int or p['UserUnit']!=1:raise ValueError('geometry')
  pixels=[math.ceil(2*x)for x in b[2:]]
  if max(pixels)>4096 or math.prod(pixels)>6000000:raise ValueError('frame cap')
  rows.append(dict(PDF_page=n,MediaBox=b,pixels=pixels))
 total=sum(math.prod(x['pixels'])*3 for x in rows)
 if total>40*2**20:raise ValueError('RGB cap')
 return dict(page_count=value['page_count'],pages=rows,DPI=144,aggregate_RGB_bytes=total)
