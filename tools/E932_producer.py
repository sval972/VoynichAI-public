"""A: exact list filters, direct predicates, streaming hash and struct header walk."""
import hashlib,struct,os
def header(b):
 if type(b)is not bytes or b[:2]!=b'\xff\xd8':raise ValueError('SOI')
 pos=2;frame=None
 while True:
  if pos>=len(b)or b[pos]!=255:raise ValueError('marker boundary')
  while pos<len(b)and b[pos]==255:pos+=1
  if pos>=len(b):raise ValueError('marker EOF')
  marker=b[pos];pos+=1
  if marker in [0,1,0xd8,0xd9]or 0xd0<=marker<=0xd7:raise ValueError('standalone/order')
  if pos+2>len(b):raise ValueError('length EOF')
  length=struct.unpack('>H',b[pos:pos+2])[0]
  if length<2 or pos+length>len(b)or pos+length>65536:raise ValueError('segment length/cap')
  payload=b[pos+2:pos+length];pos+=length
  if marker in [0xc0,0xc1,0xc2,0xc3,0xc5,0xc6,0xc7,0xc9,0xca,0xcb,0xcd,0xce,0xcf]:
   if frame is not None or marker not in [0xc0,0xc2]or len(payload)<6:raise ValueError('SOF kind/count')
   precision=payload[0];height,width=struct.unpack('>HH',payload[1:5]);n=payload[5]
   if precision!=8 or not 1<=width<=10000 or not 1<=height<=10000 or n not in [1,3]or len(payload)!=6+3*n:raise ValueError('frame')
   frame=dict(width=width,height=height,precision=precision,components=n,SOF='SOF0'if marker==0xc0 else'SOF2')
  if marker==0xda:
   if frame is None or len(payload)<1 or not 1<=payload[0]<=frame['components']or len(payload)!=4+2*payload[0]:raise ValueError('SOS')
   return {**frame,'header_consumed':pos,'entropy_decoded':False,'EXIF_orientation':'UNASSESSED','complete_JPEG_validity':'UNASSESSED'}
def probe(path):
 try:
  before=os.stat(path);h=hashlib.sha256();n=0;prefix=bytearray()
  with open(path,'rb')as f:
   while True:
    block=f.read(65536)
    if not block:break
    n+=len(block)
    if n>4*2**20:raise ValueError('entity cap')
    h.update(block)
    if len(prefix)<65536:prefix.extend(block[:65536-len(prefix)])
  after=os.stat(path);stable=(before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns)
  try:info=header(bytes(prefix));error=None
  except ValueError:info=None;error='HEADER_REFUSED'
  return dict(available=True,bytes=n,SHA256=h.hexdigest(),header=info,header_error=error,stat_unchanged_during_read=stable,encoded_hash_bytes_processed=n,header_prefix_bytes_processed=len(prefix),pixel_or_entropy_decode=False)
 except FileNotFoundError:return dict(available=False,bytes=None,SHA256=None,header=None,header_error='ENTITY_ABSENT',stat_unchanged_during_read=None,encoded_hash_bytes_processed=0,header_prefix_bytes_processed=0,pixel_or_entropy_decode=False)
def evaluate(d,c,hashes,entity):
 if type(d)is not dict or set(d)!=set(['split','canvases','acquisition','exposure','eligibility','summary','seal','notice']):raise ValueError('input keys')
 e=c['expected'];page=e['page'];group=e['group'];checks={}
 owners=[(g,row)for g,row in d['split'].items()for named in row['pages']if named==page]
 checks['unique_original_TRAIN_owner']=len(owners)==1 and owners[0][0]==group and owners[0][1]['split']=='train'
 canvases=[row for row in d['canvases']['canvases']if row['canvas_id']==e['canvas_id']or row['label']==e['label']]
 checks['unique_literal_canvas_and_label']=len(canvases)==1 and canvases[0]['canvas_id']==e['canvas_id']and canvases[0]['label']==e['label']
 checks['canvas_image_URL_and_dimensions']=len(canvases)==1 and canvases[0]['width']==e['width']and canvases[0]['height']==e['height']and len(canvases[0]['images'])==1 and canvases[0]['images'][0]['id']==e['url']and canvases[0]['images'][0]['width']==e['width']and canvases[0]['images'][0]['height']==e['height']
 checks['rights_not_invented']=d['canvases']['rights']is None
 rows=[r for r in d['acquisition']['images']if r['page']==page]
 checks['unique_acquisition_source_record']=len(rows)==1
 if len(rows)==1:
  r=rows[0];checks['acquisition_fields_exact']=all(r[k]==v for k,v in dict(url=e['url'],canvas_id=e['canvas_id'],path=e['source_path'],sha256=e['SHA256'],bytes=e['bytes'],dimensions=[e['width'],e['height']],status='acquired',viewing_envelope=e['mask']).items())
  checks['recorded_successful_attempt']=len(r['attempts'])==1 and r['attempts'][0]['status']==200 and r['attempts'][0]['resolved_url']==e['url']and r['attempts'][0]['content_type']=='image/jpeg'
 else:checks['acquisition_fields_exact']=checks['recorded_successful_attempt']=False
 seal=d['seal'];checks['old_seal_bindings_agree']=seal['status']=='pass'and seal['hashes'].get(e['source_path'])==e['SHA256']and all(seal['hashes'].get(c['metadata_paths'][key])==hashes[key]for key in ['acquisition','exposure'])
 exposure=d['exposure'];checks['old_known_development_view_and_mask']=exposure['all_selected_main_pages_training']is True and page in exposure['viewed_main_pages']and exposure['viewing_envelopes'].get(page)==e['mask']
 eligibility=[r for r in d['eligibility']if r['group']==group]
 checks['original_E329_eligibility']=len(eligibility)==1 and eligibility[0]['original_split']=='train'and eligibility[0]['eligible_train']is True and eligibility[0]['documentary_excluded']is False and eligibility[0]['exclusion_reasons']==[]
 summary=d['summary'];checks['failed_fivefold_gate_preserved']=summary['joint_readiness_pass']is False and summary['predictions']['metadata_five_fold_readiness']is False and summary['eligible_train_groups']==e['eligible_groups']and summary['eligible_fold_support']['0']==0 and summary['eligible_fold_support']['2']==0
 notice=d['notice'];checks['reserved_notice_uncertainty_preserved']=notice['unlocated_examples_remain_unreconciled']is True and all(r['group']!=group for r in notice['conditional_reserved_groups'])
 checks['entity_available']=entity['available']is True
 checks['current_size_SHA256_and_stability']=entity['bytes']==e['bytes']and entity['SHA256']==e['SHA256']and entity['stat_unchanged_during_read']is True
 info=entity['header'];checks['encoded_header_dimensions']=info is not None and info['width']==e['width']and info['height']==e['height']
 m=e['mask'];checks['mask_integer_in_encoded_frame_only']=type(m)is list and len(m)==4 and all(type(x)is int for x in m)and 0<=m[0]<m[2]<=e['width']and 0<=m[1]<m[3]<=e['height']
 # Type equality is explicit: metadata integer fields cannot borrow bool/float equality.
 ints=[e['width'],e['height'],e['bytes'],summary['eligible_fold_support']['0'],summary['eligible_fold_support']['2']]+([rows[0]['bytes']]+rows[0]['dimensions']if len(rows)==1 else[])
 if len(canvases)==1:ints +=[canvases[0]['width'],canvases[0]['height']]+[v for im in canvases[0]['images']for v in [im['width'],im['height']]]
 checks['integer_types_exact']=all(type(v)is int for v in ints)
 ok=all(checks.values())
 facts=dict(page=page,group=group,nominal_role='train',URL=e['url'],canvas_id=e['canvas_id'],entity_SHA256=entity['SHA256'],encoded_dimensions=[e['width'],e['height']],old_mask=m,known_development_exposure=True,rights=None)if ok else None
 return dict(checks=checks,prediction_pass=ok,facts=facts,physical_foliation='NOT_VERIFIED',leaf_boundary='NOT_VERIFIED',ink_truth='NOT_VERIFIED',layout_view='NOT_AUTHORIZED',H006='UNTESTED',unlocated_public_overlap='UNKNOWN')
