import struct,zlib,binascii
from decimal import Decimal,ROUND_CEILING
from tools import E911_io as io
from tools.E908_reference import pdfinfo,agree

def plan(reg):
 if reg['DPI']!=144 or type(reg['DPI'])!=int or reg['fixed_PDF_pages']!=list(range(25,33)) or any(type(x)!=int for x in reg['fixed_PDF_pages']):raise ValueError('schedule')
 source=io.read(reg['PDF_geometry_producer'])['value'];other=pdfinfo(io.local(reg['PDF_geometry_reference']).read_bytes().decode('utf8',errors='strict'),reg['expected_PDF_page_count'])
 if not agree(source,other):raise ValueError('independent geometry mismatch')
 result=[]
 for n in range(25,33):
  a=source['pages'][n-1];b=other['pages'][n-1];box=a['MediaBox']
  if a['rotation']!=0 or b['rotation']%360 or a['UserUnit']!=1 or box[:2]!=[0,0] or b['MediaBox'][:2]!=[0,0]:raise ValueError('origin/rotation/unit')
  px=[int((Decimal(str(t))*Decimal(2)).to_integral_value(rounding=ROUND_CEILING)) for t in box[2:]]
  refpx=[int((Decimal(t)*Decimal(2)).to_integral_value(rounding=ROUND_CEILING)) for t in b['rounded_box_tokens']['MediaBox'][2:]]
  if px!=refpx or min(px)<=0 or max(px)>4096 or px[0]*px[1]>6000000:raise ValueError('exact pixel plan unsupported')
  result.append(dict(PDF_page=n,pixels=px,MediaBox=box,rotation=0,UserUnit=1))
 total=sum(r['pixels'][0]*r['pixels'][1]*3 for r in result)
 if total>41943040:raise ValueError('RGB cap')
 return dict(page_count=source['page_count'],DPI=144,pages=result,aggregate_RGB_bytes=total,default_MediaBox_full_frame=True)

def png(path,pixels):
 raw=io.local(path).read_bytes()
 if len(raw)>25165824 or raw[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('PNG cap/signature')
 offset=8;idat=[];first=True;ended=False;sawdata=False;afterdata=False
 while offset<len(raw):
  if offset+12>len(raw):raise ValueError('truncated chunk')
  size=int.from_bytes(raw[offset:offset+4],'big');kind=raw[offset+4:offset+8];stop=offset+12+size
  if stop>len(raw) or any(not(65<=c<=90 or 97<=c<=122) for c in kind):raise ValueError('chunk bounds/type')
  data=raw[offset+8:offset+8+size];crc=int.from_bytes(raw[offset+8+size:stop],'big')
  if binascii.crc32(kind+data)&0xffffffff!=crc:raise ValueError('CRC')
  if first:
   if kind!=b'IHDR' or size!=13 or list(struct.unpack('>II',data[:8]))!=pixels or data[8:]!=bytes([8,2,0,0,0]):raise ValueError('IHDR')
   first=False
  elif kind==b'IHDR':raise ValueError('duplicate IHDR')
  elif kind==b'IDAT':
   if afterdata:raise ValueError('nonconsecutive IDAT')
   sawdata=True;idat.append(data)
  elif kind==b'IEND':
   if size or stop!=len(raw) or not sawdata:raise ValueError('IEND')
   ended=True
  else:
   if sawdata:afterdata=True
   if kind[0]&32==0 and kind!=b'PLTE':raise ValueError('unsupported critical chunk')
  offset=stop
 if not ended:raise ValueError('missing IEND')
 expected=pixels[1]*(1+3*pixels[0]);d=zlib.decompressobj();decoded=d.decompress(b''.join(idat),expected+1)
 if len(decoded)!=expected or not d.eof or d.unused_data or d.unconsumed_tail:raise ValueError('IDAT row lengths/stream')
 stride=1+3*pixels[0]
 if any(decoded[i]not in range(5) for i in range(0,expected,stride)):raise ValueError('filter byte')
 return dict(path=path,sha256=io.sha(path),bytes=len(raw),pixels=pixels,mode='RGB',full_frame=True)

def base_observation(v,page):
 # Independent schema implementation; this verifies recording, not visual truth.
 io.scalar(v)
 if not isinstance(v,dict) or set(v)!={'PDF_page','view_status','printed_page_labels','content_types','visible_literals','plate_or_plant_image_visible','plant_label_visible','observations','inferences','unknowns'}:return False
 if type(v['PDF_page'])!=int or v['PDF_page']!=page or v['view_status']not in ('COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','RESIZED'):return False
 for k in ('printed_page_labels','content_types','observations','inferences','unknowns'):
  if not isinstance(v[k],list) or any(type(s)!=str or not 0<len(s)<=2000 for s in v[k]):return False
 if not v['content_types'] or set(v['content_types'])-{'COVER','DIGITIZATION_NOTICE','BLANK','TITLE','FRONTMATTER','PROSE','BOTANICAL_PLATE','OTHER','UNKNOWN'}:return False
 if any(v[k]not in ('YES','NO','UNKNOWN') for k in ('plate_or_plant_image_visible','plant_label_visible')):return False
 if not isinstance(v['visible_literals'],list) or len(v['visible_literals'])>32:return False
 for x in v['visible_literals']:
  if not isinstance(x,dict) or set(x)!={'text','role','confidence','basis'} or type(x['text'])!=str or not 0<len(x['text'])<=1000 or x['role']not in ('TITLE','VOLUME','DATE','AUTHOR','PUBLISHER','PLATE_IDENTIFIER','PLANT_LABEL','CONTENTS_LOCATOR','SECTION_HEADING','OTHER') or x['confidence']not in ('HIGH','MEDIUM','LOW') or x['basis']not in ('PRINTED_PUBLICATION','DIGITIZATION_OVERLAY','STAMP_OR_HANDWRITING','OTHER'):return False
 return True

def unused_bibliographic_inventory(rows):
 complete=[r for r in rows if r['view_status']=='COMPLETE'];refs=[]
 for r in complete:
  for index,literal in enumerate(r['visible_literals']):
   if literal['confidence']=='HIGH' and literal['basis']=='PRINTED_PUBLICATION' and literal['role']in ('TITLE','VOLUME','DATE','AUTHOR','PUBLISHER'):refs.append({'PDF_page':r['PDF_page'],'literal_index':index,**literal})
 return dict(complete_pages=[r['PDF_page'] for r in complete],HIGH_printed_bibliographic_literals=refs,complete_HIGH_title_in_fixed_window=any(ref['role']=='TITLE' for ref in refs),complete_pages_with_plant_images=[r['PDF_page'] for r in complete if r['plate_or_plant_image_visible']=='YES'],complete_pages_with_plant_labels=[r['PDF_page'] for r in complete if r['plant_label_visible']=='YES'],global_XML_leaf_to_PDF_mapping='UNVERIFIED',no_botanical_or_model_admission=True)

from tools import E911_pair_reference as links
def observation(v,page):
 keys={"PDF_page","view_status","printed_page_labels","content_types","visible_literals","plate_or_plant_image_visible","plant_label_visible","observations","inferences","unknowns"}
 try:return base_observation({k:v[k] for k in keys},page) and links.extension(v)
 except (KeyError,TypeError,ValueError):return False
def inventory(rows):
 return links.inventory(rows)
