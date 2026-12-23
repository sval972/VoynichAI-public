from pathlib import Path
import sys,os,copy,math
R=Path(__file__).resolve().parents[1];source,out=sys.argv[1:];root=R/out;prefix=root/'source_cache';assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not prefix.exists();prefix.mkdir();sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools import E893_io as io
from tools.E888_session import begin,imports,stage,finish
from tools.E893_preprocess import produce,reference,secondary_producer,secondary_manual
from tools.E893_controls import build
from tools.E892_patterns import CASES,pixel
from tools.E892_producer import recipe
assert io.synthetic(source)and io.synthetic(out);inputs=io.read(source);reg=inputs['reg'];ctx=begin(reg,inputs['inventory'],str(prefix),out,[source]);cases=[];start=io.now()
with ctx['adapter']:
 modules=imports(ctx);torch=modules['torch'];np=modules['numpy'];from PIL import Image
 from open_clip.transform import image_transform
 secondary=image_transform(224,is_train=False,mean=reg['primary_mean'],std=reg['primary_std']);assert recipe(secondary)==reg['expected_secondary_recipe'];stage(ctx,'OWNED_RGB_CURRENT_PREPROCESS')
 for name,w,h,kind in CASES:
  raw=bytes(c for y in range(h)for x in range(w)for c in pixel(x,y,kind));image=Image.frombytes('RGB',(w,h),raw);p,pm=produce(image,reg,Image,np,torch);q,qm=reference(image,reg,Image,np,torch);assert torch.equal(p,q)and pm==qm and torch.isfinite(p).all().item();a,am=secondary_producer(image,reg,Image,np,torch);b,bm=secondary_manual(image,reg,Image,torch);actual=secondary(image);assert torch.equal(a,b)and am==bm and float((actual-a).abs().max())<=2e-6;cases.append('current_primary_and_secondary_owned_'+name)
  if kind in ['white','black','colour']:
   constants={'white':[255,255,255],'black':[0,0,0],'colour':[12,128,240]}[kind];x=112;y=112
   for c in range(3):assert abs(float(p[c,y,x])-(constants[c]/255-reg['primary_mean'][c])/reg['primary_std'][c])<=2e-6
   cases.append('analytic_constant_center_'+name)
 stage(ctx,'OWNED_CONTROL_BUILDER_STUB_GLYPHS');owned=copy.deepcopy(reg);owned.update(canvas=[11,17],margin=1,line_advance=4);fontpath=out+'/OWNED_BYTES_NOT_A_FONT.bin';io.local(fontpath).open('xb').write(b'OWNED_NOT_A_FONT');owned['font_source']=dict(path=fontpath,**io.identity(io.local(fontpath)));calls=[]
 class FakeFont:
  def getlength(self,s):return len(s)*.75
  def getbbox(self,s,anchor):assert anchor=='lt';return (0,0,math.ceil(len(s)*.75),2)
 class FontAPI:
  class Layout:BASIC=0
  @staticmethod
  def truetype(path,size,layout_engine):assert path==str(io.local(fontpath))and size==48 and layout_engine==0;return FakeFont()
 class Painter:
  def __init__(self,image):self.image=image
  def text(self,xy,text,font,fill,anchor,stroke_width,spacing):assert isinstance(font,FakeFont)and fill==(0,0,0)and anchor=='lt'and stroke_width==spacing==0;self.image.putpixel(xy,fill);calls.append(dict(xy=list(xy),text=text))
 class DrawAPI:Draw=Painter
 from tools.E892_layout import compile as layout
 for i,item in enumerate(owned['design']['items']):
  path=out+'/OWNED_RGB_SOURCE_'+str(i)+'.png';Image.new('RGB',(11,17),(12+i,80,120)).save(io.local(path));item['image_path']=path;item['image_sha256']=io.sha(path);item['source_heading']['text']='OWNED '+chr(65+i)
 owned['expected_heading_layouts']=[layout(item['source_heading']['text'],FakeFont(),owned)for item in owned['design']['items']];outputs=[]
 for mode in ['producer','reference']:
  folder=out+'/'+mode+'_owned_controls';io.local(folder).mkdir();images,records,identities=build(mode,owned,Image,FontAPI,DrawAPI,folder);assert len(images)==len(records)==13 and images[-1].tobytes()==b'\xff'*(11*17*3);outputs.append([r['pixel_SHA256']for r in records])
 assert outputs[0]==outputs[1]and len(calls)==8;cases.append('owned_control_builder_both_paths_13images_fake_font_explicit_draw_contract');cases.append('no_actual_font_parser_source_control_prompt_or_model')
value=finish(ctx);assert not value['denied_audit_attempts']and value['source_cache_pyc_count']==0;value.update(owned_checks=cases,actual_source_controls_realprompts_fontparses_weightreads_modelinference=0,real_fixed_target_imports=len(reg['primary_imports']),current_recipe=recipe(secondary),fake_glyph_stub_not_rendering_validation=True);io.write(out+'/receipt.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),source_SHA256=io.sha(source),execution_start_utc=start,value=value));print('E893 current owned RGB runtime checks complete; no actual control or model inference')
