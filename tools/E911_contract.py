import math,struct
from tools import E911_io as io
from tools.E908_contract import geometry
ROLES=['TITLE','VOLUME','DATE','AUTHOR','PUBLISHER','PLATE_IDENTIFIER','PLANT_LABEL','CONTENTS_LOCATOR','SECTION_HEADING','OTHER']
TYPES=['COVER','DIGITIZATION_NOTICE','BLANK','TITLE','FRONTMATTER','PROSE','BOTANICAL_PLATE','OTHER','UNKNOWN']

def plan(reg):
 if reg['fixed_PDF_pages']!=list(range(25,33)) or any(type(n)is not int for n in reg['fixed_PDF_pages']) or type(reg['DPI'])is not int or reg['DPI']!=144:raise ValueError('fixed schedule')
 value=io.read(reg['PDF_geometry_producer'])['value'];geometry(value)
 if value['page_count']!=reg['expected_PDF_page_count']:raise ValueError('count')
 rows=[]
 for n in reg['fixed_PDF_pages']:
  p=value['pages'][n-1];box=p['MediaBox']
  if box[:2]!=[0,0] or p['rotation']!=0 or p['UserUnit']!=1:raise ValueError('full frame origin/rotation/unit')
  pixels=[math.ceil(box[2]*2),math.ceil(box[3]*2)]
  if max(pixels)>4096 or math.prod(pixels)>6000000:raise ValueError('frame cap')
  rows.append(dict(PDF_page=n,pixels=pixels,MediaBox=box,rotation=0,UserUnit=1))
 rgb=sum(math.prod(p['pixels'])*3 for p in rows)
 if rgb>40*1024**2:raise ValueError('RGB cap')
 return dict(page_count=value['page_count'],DPI=144,pages=rows,aggregate_RGB_bytes=rgb,default_MediaBox_full_frame=True)

def png(path,pixels):
 from PIL import Image
 raw=io.local(path).read_bytes()
 if raw[:8]!=b'\x89PNG\r\n\x1a\n' or len(raw)<33 or raw[12:16]!=b'IHDR' or list(struct.unpack('>II',raw[16:24]))!=pixels or raw[24:29]!=bytes([8,2,0,0,0]):raise ValueError('PNG envelope')
 with Image.open(io.local(path)) as image:
  if image.mode!='RGB' or image.format!='PNG' or list(image.size)!=pixels:raise ValueError('PNG dimensions')
  image.load()
  if len(image.tobytes())!=math.prod(pixels)*3:raise ValueError('RGB length')
 return dict(path=path,sha256=io.sha(path),bytes=len(raw),pixels=pixels,mode='RGB',full_frame=True)

def base_observation(v,page):
 io.scalar(v)
 if type(v)is not dict or set(v)!=set(['PDF_page','view_status','printed_page_labels','content_types','visible_literals','plate_or_plant_image_visible','plant_label_visible','observations','inferences','unknowns']):raise ValueError('observation keys')
 if type(v['PDF_page'])is not int or v['PDF_page']!=page or v['view_status']not in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','RESIZED']:raise ValueError('view status/page')
 for key in ['printed_page_labels','observations','inferences','unknowns','content_types']:
  if type(v[key])is not list or any(type(x)is not str or not x or len(x)>2000 for x in v[key]):raise ValueError('string arrays')
 if not v['content_types'] or any(x not in TYPES for x in v['content_types']):raise ValueError('content types')
 for key in ['plate_or_plant_image_visible','plant_label_visible']:
  if v[key]not in ['YES','NO','UNKNOWN']:raise ValueError('visibility')
 if type(v['visible_literals'])is not list or len(v['visible_literals'])>32:raise ValueError('literal list')
 for x in v['visible_literals']:
  if type(x)is not dict or set(x)!=set(['text','role','confidence','basis']) or type(x['text'])is not str or not x['text'] or len(x['text'])>1000 or x['role']not in ROLES or x['confidence']not in ['HIGH','MEDIUM','LOW'] or x['basis']not in ['PRINTED_PUBLICATION','DIGITIZATION_OVERLAY','STAMP_OR_HANDWRITING','OTHER']:raise ValueError('source literal')
 return True

def unused_bibliographic_inventory(rows):
 refs=[]
 for row in rows:
  for i,x in enumerate(row['visible_literals']):
   if row['view_status']=='COMPLETE' and x['basis']=='PRINTED_PUBLICATION' and x['confidence']=='HIGH' and x['role']in ['TITLE','VOLUME','DATE','AUTHOR','PUBLISHER']:
    refs.append(dict(PDF_page=row['PDF_page'],literal_index=i,**x))
 return dict(complete_pages=[r['PDF_page'] for r in rows if r['view_status']=='COMPLETE'],HIGH_printed_bibliographic_literals=refs,complete_HIGH_title_in_fixed_window=any(x['role']=='TITLE' for x in refs),complete_pages_with_plant_images=[r['PDF_page'] for r in rows if r['view_status']=='COMPLETE' and r['plate_or_plant_image_visible']=='YES'],complete_pages_with_plant_labels=[r['PDF_page'] for r in rows if r['view_status']=='COMPLETE' and r['plant_label_visible']=='YES'],global_XML_leaf_to_PDF_mapping='UNVERIFIED',no_botanical_or_model_admission=True)

from tools import E911_pairs as links
def observation(v,page):
 base_observation({k:v[k] for k in links.BASE},page)
 return links.extension(v)
def inventory(rows):
 return links.inventory(rows)
