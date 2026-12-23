import hashlib,math
from tools import E892_layout as layout
from tools.E892_enum import normalize,scalar_attributes
from tools.E892_patterns import CASES
def recipe(transform):
 ts=transform.transforms;assert len(ts)==5;names=[type(t).__name__ for t in ts];assert names==['Resize','CenterCrop','function','ToTensor','Normalize'];assert ts[0].size==224 and normalize(ts[0].interpolation)['value']=='bicubic' and ts[0].max_size is None;assert list(ts[1].size)==[224,224];assert ts[2].__name__=='_convert_to_rgb' and ts[2].__module__=='open_clip.transform'
 scalar_attributes(ts[0],ts[1],ts[4])
 return dict(stages=names,resize=dict(size=ts[0].size,interpolation=normalize(ts[0].interpolation)['value'],interpolation_enum=normalize(ts[0].interpolation),max_size=ts[0].max_size,antialias=ts[0].antialias),crop=list(ts[1].size),RGB_function=[ts[2].__module__,ts[2].__name__],mean=list(ts[4].mean),std=list(ts[4].std),normalize_inplace=ts[4].inplace)
def execute(reg,headings,font,Image,ImageDraw,np,torch,transform,out,progress):
 records=[]
 for name,w,h,kind in CASES:
  yy,xx=np.indices((h,w));array=np.zeros((h,w,3),dtype=np.uint8)
  if kind=='white':array[:]=255
  elif kind=='black':array[:]=0
  elif kind=='colour':array[:]=[12,128,240]
  else:array[:,:,0]=(17*xx+3*yy)%256;array[:,:,1]=(7*xx+11*yy)%256;array[:,:,2]=(xx+19*yy)%256
  image=Image.fromarray(array);nw,nh,x,y,pr,pb=layout.fit(w,h);primary=Image.new('RGB',(224,224),(255,255,255));primary.paste(image.resize((nw,nh),Image.Resampling.BICUBIC),(x,y));p=np.asarray(primary).transpose(2,0,1).astype(np.float32)/np.float32(255);mean=np.asarray(reg['primary_mean'],dtype=np.float32)[:,None,None];std=np.asarray(reg['primary_std'],dtype=np.float32)[:,None,None];normal=(p-mean)/std;truth=(np.asarray(primary).transpose(2,0,1).astype(np.float64)/255-np.asarray(reg['primary_mean'])[:,None,None])/np.asarray(reg['primary_std'])[:,None,None];error=float(np.max(np.abs(normal.astype(np.float64)-truth)))
  sw,sh=(224,(h*224)//w) if w<=h else ((w*224)//h,224);secondary=image.resize((sw,sh),Image.Resampling.BICUBIC);cx=round((sw-224)/2);cy=round((sh-224)/2);secondary=secondary.crop((cx,cy,cx+224,cy+224));expected=(np.asarray(secondary).transpose(2,0,1).astype(np.float32)/np.float32(255)-mean)/std;actual=transform(image);assert list(actual.shape)==[3,224,224] and actual.dtype==torch.float32 and str(actual.device)=='cpu' and bool(torch.isfinite(actual).all());difference=float(np.max(np.abs(actual.numpy()-expected)));assert error<=2e-6 and difference<=2e-6
  records.append(dict(name=name,source=[w,h],source_pixel_SHA256=hashlib.sha256(array.tobytes()).hexdigest(),fit=[nw,nh,x,y,pr,pb],primary_pixel_SHA256=hashlib.sha256(primary.tobytes()).hexdigest(),primary_F32_SHA256=hashlib.sha256(normal.astype('<f4').tobytes()).hexdigest(),primary_F64_maxabs=error,secondary_resize=[sw,sh],secondary_crop=[cx,cy],secondary_pixel_SHA256=hashlib.sha256(secondary.tobytes()).hexdigest(),secondary_F32_SHA256=hashlib.sha256(actual.numpy().astype('<f4').tobytes()).hexdigest(),secondary_reference_maxabs=difference))
  progress['completed_synthetic_cases']=len(records)
 layouts=[layout.compile(h,font,reg) for h in headings];progress['completed_heading_layouts']=len(layouts);synthetic=layout.compile(reg['synthetic_phrase'],font,reg);canvas=Image.new('RGB',tuple(reg['canvas']),(255,255,255));draw=ImageDraw.Draw(canvas)
 for line in synthetic['lines']:draw.text((line['x'],line['y']),line['text'],font=font,fill=(0,0,0),anchor='lt',stroke_width=0,spacing=0)
 path=out+'/producer_synthetic_font.png';canvas.save(path);progress['synthetic_raster_saved']=True;ink=Image.eval(canvas.convert('L'),lambda v:255-v).getbbox();assert ink and ink[0]>=32 and ink[2]<=700 and ink[1]>=32 and ink[3]<=1222
 return dict(recipe=recipe(transform),cases=records,heading_layouts=layouts,synthetic_layout=synthetic,synthetic_pixel_SHA256=hashlib.sha256(canvas.tobytes()).hexdigest(),synthetic_ink_bbox=list(ink),synthetic_png_path=path,actual_control_pixels_created=0,model_weight_reads_or_forwards=0,ready=True)
