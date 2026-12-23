import re,math
from decimal import Decimal as D
from tools.E839_reference_v3 import pixels
from tools import E847_io as io
def pdfinfo(text,pages):
 if type(pages)is not list or pages!=list(range(9,15)) or any(type(x)is not int for x in pages):raise ValueError('fixed schedule')
 count=re.search(r'^Pages:\s+(\d+)\s*$',text,re.M);encrypted=re.search(r'^Encrypted:\s+(.+)$',text,re.M)
 if not count or int(count[1])!=21 or not encrypted or encrypted[1].strip()!='no':raise ValueError('container')
 rows=[]
 for n in pages:
  size=re.findall(r'^Page\s+'+str(n)+r'\s+size:\s+([\d.]+)\s+x\s+([\d.]+)\s+pts(?:\s+.*)?$',text,re.M);rot=re.findall(r'^Page\s+'+str(n)+r'\s+rot:\s+(-?\d+)\s*$',text,re.M)
  if len(size)!=1 or len(rot)!=1:raise ValueError('unsupported geometry output')
  w,h=map(float,size[0]);r=int(rot[0]);rows.append(dict(PDF_page=n,width=w,height=h,rotation=r,unit=1,pixels=pixels(w,h,r,1)))
 rgb=sum(math.prod(x['pixels'])*3 for x in rows)
 if rgb>64*1024**2:raise ValueError('RGB cap')
 return dict(page_count=21,pages=rows,aggregate_RGB_bytes=rgb,DPI=144,fixed_PDF_pages=pages,no_text_extraction=True)
def _agrees_strict(a,b):
 if any(a[k]!=b[k] for k in ['page_count','aggregate_RGB_bytes','DPI','fixed_PDF_pages','no_text_extraction']) or len(a['pages'])!=len(b['pages']):return False
 for x,y in zip(a['pages'],b['pages']):
  if x['PDF_page']!=y['PDF_page'] or x['pixels']!=y['pixels'] or x['rotation']%360!=y['rotation']%360 or x['unit']!=1 or y['unit']!=1:return False
  if any(abs(D(str(x[k]))-D(str(y[k])))>D('0.001') for k in ['width','height']):return False
 return True
def agrees(a,b):
 try:return _agrees_strict(a,b)
 except (KeyError,TypeError,ValueError,ArithmeticError):return False

def observation(v,row):
 from tools.E839_reference_v3 import observation as previous
 io.scalar(v)
 if not previous(v,row) or not isinstance(v.get('figure_regions'),list) or not isinstance(v.get('public_native_or_model_examples'),list) or any(not isinstance(x,str) for x in v['public_native_or_model_examples']):return False
 for x in v['visible_literals']:
  if x.get('basis') not in ('FIGURE_CAPTION','VISIBLE_PANEL_LABEL','DIRECT_PROSE') or x['role'] not in ['FIGURE_CAPTION','PANEL_SOURCE_LABEL','ANNOTATION_LABEL','OTHER']:return False
 identities=[]
 for g in v['figure_regions']:
  if set(g)!=set(['local_id','printed_figure_number','continuation','printed_panel_labels','uncertain_graphical_grouping']) or not isinstance(g['local_id'],str) or not g['local_id'].startswith('P'+str(row['PDF_page']).zfill(2)+'-G') or g['local_id'] in identities:return False
  identities.append(g['local_id'])
  if g['printed_figure_number'] is not None and type(g['printed_figure_number'])!=int:return False
  if type(g['continuation'])!=bool or type(g['uncertain_graphical_grouping'])!=bool or not isinstance(g['printed_panel_labels'],list) or any(not isinstance(x,str) or not x for x in g['printed_panel_labels']) or len(g['printed_panel_labels'])!=len(set(g['printed_panel_labels'])):return False
 return True
