"""Owned metadata/marker fixtures, never a valid-decoder or real-source claim."""
import copy,hashlib,struct
from tools import E932_io as io
def segment(code,payload):return bytes([255,code])+struct.pack('>H',len(payload)+2)+payload
def jpeg(w=8,h=9,channels=3,kind=0xc0):
 frame=bytes([8])+struct.pack('>HH',h,w)+bytes([channels])+b''.join(bytes([i+1,0x11,0])for i in range(channels))
 scan=bytes([channels])+b''.join(bytes([i+1,0])for i in range(channels))+bytes([0,63,0])
 return b'\xff\xd8'+segment(kind,frame)+segment(0xda,scan)+b'\x00\xff\xd9'
def make(root,name,mut=None,raw=None,absent=False,probe=''):
 folder=root+'/'+name;io.local(folder).mkdir(parents=True,exist_ok=False);entity=folder+'/source.jpg';blob=jpeg()if raw is None else raw
 if not absent:io.local(entity).open('xb').write(blob)
 e=dict(page='fixture-r',group='fixture',label={'none':['fixture-r']},url='https://example.invalid/fixture.jpg',canvas_id='https://example.invalid/canvas',source_path=entity,SHA256=hashlib.sha256(blob).hexdigest(),bytes=len(blob),width=8,height=9,mask=[1,1,7,8],eligible_groups=['fixture','owned2','owned3','owned4'])
 canvas=dict(canvas_id=e['canvas_id'],label=e['label'],width=8,height=9,images=[dict(id=e['url'],width=8,height=9)])
 data=dict(split={'fixture':dict(split='train',pages=['fixture-r','fixture-v'])},canvases=dict(canvases=[canvas],rights=None),acquisition=dict(images=[dict(page=e['page'],url=e['url'],canvas_id=e['canvas_id'],path=entity,sha256=e['SHA256'],bytes=e['bytes'],dimensions=[8,9],status='acquired',viewing_envelope=e['mask'],attempts=[dict(status=200,resolved_url=e['url'],content_type='image/jpeg')])]),exposure=dict(all_selected_main_pages_training=True,viewed_main_pages=[e['page']],viewing_envelopes={e['page']:e['mask']}),eligibility=[dict(group=e['group'],original_split='train',eligible_train=True,documentary_excluded=False,exclusion_reasons=[])],summary=dict(joint_readiness_pass=False,predictions=dict(metadata_five_fold_readiness=False),eligible_train_groups=e['eligible_groups'],eligible_fold_support={'0':0,'1':1,'2':0,'3':1,'4':2}),notice=dict(unlocated_examples_remain_unreconciled=True,conditional_reserved_groups=[dict(group='other_reserved')]))
 if mut:mut(data,e)
 paths={key:folder+'/'+key+'.json'for key in ['split','canvases','acquisition','exposure','eligibility','summary','notice','seal']}
 for key in data:io.write(paths[key],data[key])
 seal=dict(status='pass',hashes={entity:e['SHA256'],paths['acquisition']:io.sha(paths['acquisition']),paths['exposure']:io.sha(paths['exposure'])})
 io.write(paths['seal'],seal);data['seal']=seal
 case=dict(metadata_paths=paths,metadata_SHA256={key:io.sha(path)for key,path in paths.items()},entity_path=entity,expected=e,audit_probe=probe)
 target=folder+'/case.json';io.write(target,case);return target,case,data
