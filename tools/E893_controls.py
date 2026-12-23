"""Actual controls only when called by the permitted audited runtime."""
import hashlib
from pathlib import Path
from tools import E893_masks as masks
def build(mode,reg,Image,ImageFont,ImageDraw,out):
 from tools import E893_io as io
 if mode=='producer':from tools.E892_layout import compile as layout
 else:from tools.E892_layout_reference import compile as layout
 W,H=reg['canvas'];font=ImageFont.truetype(str(io.local(reg['font_source']['path'])),size=48,layout_engine=ImageFont.Layout.BASIC);raw=[];masked=[];text=[];records=[];identities=[]
 for index,item in enumerate(reg['design']['items']):
  path=io.local(item['image_path']);before=io.identity(path,reg['source_byte_cap']);assert before['SHA256']==item['image_sha256'];identities.append(dict(path=item['image_path'],**before))
  with Image.open(path)as source:assert source.mode=='RGB' and list(source.size)==[W,H];source.load();frame=source.copy()
  original=frame.tobytes();altered=masks.producer(original,W,H)if mode=='producer'else masks.reference(original,W,H);assert masks.verify(original,altered,W,H);raw.append(frame);masked.append(Image.frombytes('RGB',(W,H),altered));geometry=layout(item['source_heading']['text'],font,reg);assert geometry==reg['expected_heading_layouts'][index];canvas=Image.new('RGB',(W,H),(255,255,255));draw=ImageDraw.Draw(canvas)
  for line in geometry['lines']:draw.text((line['x'],line['y']),line['text'],font=font,fill=(0,0,0),anchor='lt',stroke_width=0,spacing=0)
  text.append(canvas);assert io.identity(path,reg['source_byte_cap'])==before
 images=raw+masked+text+[Image.new('RGB',(W,H),(255,255,255))]
 from tools.E893_scores import row_order
 for label,image in zip(row_order(reg['design']['plate_order'])[:13],images):
  filename=label['condition']+'_'+('NONE'if label['plate']is None else str(label['plate']))+'.png';path=out+'/'+filename;image.save(path);records.append(dict(condition=label['condition'],plate=label['plate'],pixels=[W,H],mode='RGB',pixel_SHA256=hashlib.sha256(image.tobytes()).hexdigest(),PNG_path=path,PNG_bytes=Path(path).stat().st_size,PNG_SHA256=io.sha(path)))
 assert len(images)==len(records)==13;return images,records,identities
