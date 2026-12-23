"""B: counted identity relations, independent byte-index header walker and hash chunks."""
import os,hashlib
def header(raw):
 if type(raw)!=bytes or len(raw)<2 or raw[0]!=255 or raw[1]!=216:raise ValueError('start')
 cursor=2;frames=[]
 while cursor<len(raw):
  if raw[cursor]!=255:raise ValueError('prefix')
  while cursor<len(raw)and raw[cursor]==255:cursor+=1
  if cursor==len(raw):raise ValueError('end')
  code=raw[cursor];cursor+=1
  if code in [0,1,216,217]or code in range(208,216):raise ValueError('unexpected standalone')
  if cursor+1>=len(raw):raise ValueError('length')
  count=256*raw[cursor]+raw[cursor+1];stop=cursor+count
  if count<2 or stop>len(raw)or stop>65536:raise ValueError('extent')
  begin=cursor+2;size=count-2
  if code in [192,193,194,195,197,198,199,201,202,203,205,206,207]:
   if frames or code not in [192,194]or size<6:raise ValueError('frame number/kind')
   p=raw[begin];h=256*raw[begin+1]+raw[begin+2];w=256*raw[begin+3]+raw[begin+4];channels=raw[begin+5]
   if p!=8 or w<1 or w>10000 or h<1 or h>10000 or channels not in [1,3]or size!=6+channels*3:raise ValueError('frame values')
   frames.append(dict(width=w,height=h,precision=p,components=channels,SOF={192:'SOF0',194:'SOF2'}[code]))
  if code==218:
   if len(frames)!=1 or size<1:raise ValueError('scan order')
   ch=raw[begin]
   if ch<1 or ch>frames[0]['components']or size!=4+2*ch:raise ValueError('scan size')
   return dict(**frames[0],header_consumed=stop,entropy_decoded=False,EXIF_orientation='UNASSESSED',complete_JPEG_validity='UNASSESSED')
  cursor=stop
 raise ValueError('scan missing')
def probe(filename):
 try:
  first=os.stat(filename);digest=hashlib.sha256();length=0;head=b''
  with open(filename,'rb')as stream:
   while True:
    piece=stream.read(8191)
    if piece==b'':break
    length+=len(piece)
    if length>4194304:raise ValueError('size limit')
    digest.update(piece)
    room=65536-len(head)
    if room>0:head+=piece[:room]
  last=os.stat(filename)
  try:frame=header(head);reason=None
  except ValueError:frame=None;reason='HEADER_REFUSED'
  return dict(available=True,bytes=length,SHA256=digest.hexdigest(),header=frame,header_error=reason,stat_unchanged_during_read=first.st_size==last.st_size and first.st_mtime_ns==last.st_mtime_ns,encoded_hash_bytes_processed=length,header_prefix_bytes_processed=len(head),pixel_or_entropy_decode=False)
 except FileNotFoundError:return dict(available=False,bytes=None,SHA256=None,header=None,header_error='ENTITY_ABSENT',stat_unchanged_during_read=None,encoded_hash_bytes_processed=0,header_prefix_bytes_processed=0,pixel_or_entropy_decode=False)
def evaluate(data,case,digests,observed):
 if type(data)!=dict or sorted(data)!=['acquisition','canvases','eligibility','exposure','notice','seal','split','summary']:raise ValueError('records')
 x=case['expected'];names=[];checks={}
 for key in data['split']:
  rec=data['split'][key]
  for page in rec['pages']:
   if page==x['page']:names.append((key,rec['split']))
 checks['unique_original_TRAIN_owner']=names==[(x['group'],'train')]
 found=[]
 for canvas in data['canvases']['canvases']:
  if canvas['canvas_id']==x['canvas_id']or canvas['label']==x['label']:found.append(canvas)
 checks['unique_literal_canvas_and_label']=len(found)==1 and found[0]['canvas_id']==x['canvas_id']and found[0]['label']==x['label']
 dims=False
 if len(found)==1:
  rec=found[0];imgs=rec['images'];dims=rec['width']==x['width']and rec['height']==x['height']and len(imgs)==1
  if dims:dims=imgs[0]['id']==x['url']and imgs[0]['width']==x['width']and imgs[0]['height']==x['height']
 checks['canvas_image_URL_and_dimensions']=dims;checks['rights_not_invented']=data['canvases']['rights']is None
 acq=[]
 for record in data['acquisition']['images']:
  if record['page']==x['page']:acq.append(record)
 checks['unique_acquisition_source_record']=len(acq)==1;fields=False;attempt=False
 if len(acq)==1:
  r=acq[0];pairs=[('url',x['url']),('canvas_id',x['canvas_id']),('path',x['source_path']),('sha256',x['SHA256']),('bytes',x['bytes']),('dimensions',[x['width'],x['height']]),('status','acquired'),('viewing_envelope',x['mask'])]
  fields=True
  for key,want in pairs:
   if r[key]!=want:fields=False
  if len(r['attempts'])==1:
   t=r['attempts'][0];attempt=t['status']==200 and t['resolved_url']==x['url']and t['content_type']=='image/jpeg'
 checks['acquisition_fields_exact']=fields;checks['recorded_successful_attempt']=attempt
 seal=data['seal'];good=seal['status']=='pass'and seal['hashes'].get(x['source_path'])==x['SHA256']
 for key in ['acquisition','exposure']:
  if seal['hashes'].get(case['metadata_paths'][key])!=digests[key]:good=False
 checks['old_seal_bindings_agree']=good
 exp=data['exposure'];checks['old_known_development_view_and_mask']=exp['all_selected_main_pages_training']is True and x['page']in exp['viewed_main_pages']and exp['viewing_envelopes'].get(x['page'])==x['mask']
 eligible=[]
 for row in data['eligibility']:
  if row['group']==x['group']:eligible.append(row)
 checks['original_E329_eligibility']=len(eligible)==1 and eligible[0]['original_split']=='train'and eligible[0]['eligible_train']is True and eligible[0]['documentary_excluded']is False and eligible[0]['exclusion_reasons']==[]
 s=data['summary'];checks['failed_fivefold_gate_preserved']=s['joint_readiness_pass']is False and s['predictions']['metadata_five_fold_readiness']is False and s['eligible_train_groups']==x['eligible_groups']and s['eligible_fold_support']['0']==0 and s['eligible_fold_support']['2']==0
 known_reserved=False
 for rec in data['notice']['conditional_reserved_groups']:
  if rec['group']==x['group']:known_reserved=True
 checks['reserved_notice_uncertainty_preserved']=data['notice']['unlocated_examples_remain_unreconciled']is True and not known_reserved
 checks['entity_available']=observed['available']is True
 checks['current_size_SHA256_and_stability']=observed['bytes']==x['bytes']and observed['SHA256']==x['SHA256']and observed['stat_unchanged_during_read']is True
 f=observed['header'];checks['encoded_header_dimensions']=f is not None and f['width']==x['width']and f['height']==x['height']
 mask=x['mask'];checks['mask_integer_in_encoded_frame_only']=type(mask)==list and len(mask)==4 and all(type(a)==int for a in mask)and 0<=mask[0]<mask[2]<=x['width']and 0<=mask[1]<mask[3]<=x['height']
 integers=[x['width'],x['height'],x['bytes'],s['eligible_fold_support']['0'],s['eligible_fold_support']['2']]
 if len(acq)==1:integers.extend([acq[0]['bytes']]+acq[0]['dimensions'])
 if len(found)==1:
  integers.extend([found[0]['width'],found[0]['height']])
  for image in found[0]['images']:integers.extend([image['width'],image['height']])
 checks['integer_types_exact']=all(type(v)==int for v in integers)
 success=all(v is True for v in checks.values());facts=None
 if success:facts=dict(page=x['page'],group=x['group'],nominal_role='train',URL=x['url'],canvas_id=x['canvas_id'],entity_SHA256=observed['SHA256'],encoded_dimensions=[x['width'],x['height']],old_mask=mask,known_development_exposure=True,rights=None)
 return dict(checks=checks,prediction_pass=success,facts=facts,physical_foliation='NOT_VERIFIED',leaf_boundary='NOT_VERIFIED',ink_truth='NOT_VERIFIED',layout_view='NOT_AUTHORIZED',H006='UNTESTED',unlocated_public_overlap='UNKNOWN')
