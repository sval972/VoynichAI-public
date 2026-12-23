from pathlib import Path
import sys,copy,hashlib,struct,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
from tools.E936_pixels import validate,produce,verify,png
from tools.E936_prepare_driver import run
from PIL import Image
q=io.BASE+'/qualification/pixels';io.local(q).mkdir(parents=True,exist_ok=False)
im=Image.new('RGB',(5,4));im.putdata([((i*17+5)%256,(i*29+7)%256,(i*31+11)%256)for i in range(20)])
for fmt,name in [('PNG','source.png'),('JPEG','source.jpg')]:
 with io.local(q+'/'+name).open('xb')as f:im.save(f,format=fmt)
Image.new('L',(5,4),128).save(io.local(q+'/gray.png'))
def make(source,rectangle,dest,fmt):return dict(source=source,source_SHA256=io.sha(source),source_bytes=io.local(source).stat().st_size,source_dimensions=[5,4],source_format=fmt,envelope=rectangle,view_dimensions=[rectangle[2]-rectangle[0],rectangle[3]-rectangle[1]],view_path=dest)
source=q+'/source.png';base=make(source,[1,1,4,3],q+'/base_crop.png','PNG');rectangles=0
for x0 in range(5):
 for x1 in range(x0+1,6):
  for y0 in range(4):
   for y1 in range(y0+1,5):
    path=q+'/rectangle_'+str(rectangles)+'.png';c=make(source,[x0,y0,x1,y1],path,'PNG');a=produce(io.local(source),io.local(path),c);b=verify(io.local(source),io.local(path),c);assert a==b
    expected=bytes(channel for y in range(y0,y1)for x in range(x0,x1)for channel in (((y*5+x)*17+5)%256,((y*5+x)*29+7)%256,((y*5+x)*31+11)%256));assert hashlib.sha256(expected).hexdigest()==a['crop_pixel_SHA256'];rectangles+=1
assert rectangles==150
refusals=[]
for name,key,value in [('bool_rectangle','envelope',[True,1,4,3]),('reverse','envelope',[4,1,1,3]),('outside','envelope',[0,0,6,4]),('dimension_mismatch','view_dimensions',[2,2]),('float_dimension','source_dimensions',[5.,4]),('bool_bytes','source_bytes',True),('bad_SHA','source_SHA256','g'*64),('bad_format','source_format','TIFF'),('same_paths','view_path',source),('nonstring_path','source',4),('huge_frame','source_dimensions',[12000001,1])]:
 c=copy.deepcopy(base);c[key]=value
 try:validate(c)
 except(ValueError,TypeError):refusals.append(name)
 else:raise AssertionError(name)
def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
good=io.local(q+'/rectangle_0.png').read_bytes();hdr=good[8:33];end=chunk(b'IEND',b'');pos=33;idats=[]
while pos<len(good):n=int.from_bytes(good[pos:pos+4],'big');part=good[pos:pos+n+12];pos+=n+12;idats+=([part]if part[4:8]==b'IDAT'else[])
idat=b''.join(idats);bad=[('CRC',good[:-1]+bytes([good[-1]^1])),('trailing',good+b'x'),('short',good[:20]),('missing_end',good[:-12]),('duplicate_header',good[:8]+hdr+hdr+idat+end),('ancillary',good[:8]+hdr+chunk(b'tEXt',b'k\0v')+idat+end),('reversed_chunks',good[:8]+idat+hdr+end)]
for name,b in bad:
 try:png(b,[1,1])
 except ValueError:refusals.append('PNG_'+name)
 else:raise AssertionError(name)
entries=[]
def full(name,src,fmt,rect,expected=None,fault_role='',fault_kind=''):
 stem=q+'/fresh_'+name;case=stem+'_case.json';c=make(src,rect,stem+'/crop.png',fmt);io.write(case,c);a=run(case,stem,stem+'_final.json','qualification',fault_role,fault_kind);assert a['all_owned_children_ended']
 if expected:assert a['P1']==expected,name
 entries.append(dict(name=name,final=stem+'_final.json',P0=a['P0'],P1=a['P1']));return a
full('PNG',source,'PNG',[1,1,4,3],'EXACT_OLD_EXTENT_PIXELS_VERIFIED_ONLY');full('JPEG',q+'/source.jpg','JPEG',[0,0,5,4],'EXACT_OLD_EXTENT_PIXELS_VERIFIED_ONLY')
full('wrong_format',source,'JPEG',[1,1,4,3],'NOT_READY_PIXEL_CONTRACT');full('wrong_mode',q+'/gray.png','PNG',[1,1,4,3],'NOT_READY_PIXEL_CONTRACT');full('bad_bounds',source,'PNG',[0,0,6,4],'NOT_READY_PIXEL_CONTRACT')
controls=[]
for role in ['A','B']:
 for kind in ['failure','missing','deadline']:
  a=full('control_'+role+'_'+kind,source,'PNG',[1,1,4,3],fault_role=role,fault_kind=kind);assert a['P0']=='PARTIAL_REQUIRED_PIXEL_ACTOR';controls.append(dict(role=role,kind=kind,final=entries[-1]['final']))
# Corrupt a generated owned crop, then require the independent full pixel check to refuse.
c=make(source,[1,1,4,3],q+'/corruption.png','PNG');produce(io.local(source),io.local(c['view_path']),c);Image.new('RGB',(3,2),(0,0,0)).save(io.local(c['view_path']))
try:verify(io.local(source),io.local(c['view_path']),c)
except ValueError:refusals.append('whole_pixel_corruption')
else:raise AssertionError('whole pixel corruption')
io.write(io.BASE+'/pixel_qualification.json',dict(utc=io.now(),status='PASS',all_owned_rectangles=rectangles,pure_refusals=refusals,full_fresh_driver_entries=entries,real_actor_partial_controls=controls,all_owned_children_ended=True,source_free=True,no_native_source_decode_or_view=True))
print('E936 ownedpixel geometry/full-driver/process qualification PASS; no native source.')
