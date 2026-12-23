"""Reuse unchanged owned PDFs; generate only synthetic PNG/schema fixtures, no PDF authoring."""
from pathlib import Path
import sys,hashlib,struct,zlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from PIL import Image,ImageDraw,ImageFont
from tools import E1089_io as io
s=io.read(io.SPEC);root=io.BASE+'/qualification';io.owned(root).mkdir(parents=True,exist_ok=False);io.owned(root+'/.gitattributes').open('x',encoding='ascii').write('*.pdf -text -diff\n*.bin -text -diff\n*.png -text -diff\n');pdfs={}
for record in io.read('data/metadata/E1085_owned_PDF_fixtures.json')['records']:
    if record['name']not in ['one','three','rotated']:continue
    name='E1085_'+record['name'];path=root+'/inputs/'+name+'.pdf';io.owned(path).parent.mkdir(exist_ok=True);raw=io.local(record['path']).read_bytes();assert len(raw)==record['bytes']and hashlib.sha256(raw).hexdigest()==record['SHA256'];io.owned(path).open('xb').write(raw);pdfs[name]=dict(path=path,bytes=len(raw),SHA256=record['SHA256'],count=record['known_owned_page_count'],prior_owned_path=record['path'],known_blank=True,expected_page2_dimensions=[167,120]if name.endswith('rotated')else[120,167])
for name,record in io.read('data/metadata/E1088_owned_fixtures.json')['fixtures'].items():
    key='E1088_'+name;path=root+'/inputs/'+key+'.pdf';raw=io.local(record['path']).read_bytes();assert len(raw)==record['bytes']and hashlib.sha256(raw).hexdigest()==record['SHA256'];io.owned(path).open('xb').write(raw);pdfs[key]=dict(path=path,bytes=len(raw),SHA256=record['SHA256'],count=record['count'],prior_owned_path=record['path'],known_blank=name=='blank_second',expected_page2_dimensions=[1020,1320])
frame=Image.new('RGB',(600,160),'white');draw=ImageDraw.Draw(frame);font=ImageFont.truetype(str(io.local(s['font_input_root']+'/arial.ttf')),10);pairs=[];colors=[(10,40,200),(200,20,40),(20,160,40),(140,80,20),(100,20,180),(0,120,140)]
for i,label in enumerate(s['expected_labels']):
    x=10+i*95;draw.rectangle((x+25,25,x+54,64),fill=colors[i]);draw.text((x+3,82),label,font=font,fill='black');pairs.append(dict(order=i+1,expected_label=label,observed_literal=label,glyph_box=[x+25,25,x+55,65],label_box=[x,78,x+85,105],group_box=[x,20,x+85,110],localisation_confidence='HIGH',label_confidence='HIGH',association_confidence='HIGH',visual_note='OWNED synthetic rectangle and printed label; not observed source.'))
png=root+'/inputs/owned_pair.png'
with io.owned(png).open('xb')as f:frame.save(f,format='PNG')
raw=io.owned(png).read_bytes();image=dict(path=png,bytes=len(raw),SHA256=io.sha(png),dimensions=[600,160],RGB_SHA256=hashlib.sha256(frame.tobytes()).hexdigest(),synthetic_not_source_graphics=True)
padding=2097152-len(raw)-12;payload=b'Note\0'+b'A'*(padding-5);chunk=struct.pack('>I',len(payload))+b'tEXt'+payload+struct.pack('>I',zlib.crc32(b'tEXt'+payload)&0xffffffff);large=raw[:33]+chunk+raw[33:];assert len(large)==2097152;largepath=root+'/inputs/owned_2MiB_ancillary.png';io.owned(largepath).open('xb').write(large)
observation=dict(observer_count=1,independent_physical_verification=False,actual_pen_contact_ground_truth=False,complete_encoder_established=False,native_Voynich_inference=False,corresponding_groups_visually_compatible=True,frames=[dict(role=role,whole_frame_visible=True,first_example_row_unambiguous=True,row_box=[0,10,595,130],selection_note='OWNED synthetic hand-known geometry record, not a source observation.',pairs=pairs)for role in s['roles']],observations=['OWNED synthetic record only.'],inferences=[],unknowns=['No real source shape or physical reading is asserted.'],contradictions=[])
io.write(root+'/inputs/owned_observation.json',observation);io.write('data/metadata/E1089_owned_inputs.json',dict(utc=io.now(),PDFs=pdfs,synthetic_PNG=image,large_PNG=dict(path=largepath,bytes=len(large),SHA256=io.sha(largepath),dimensions=[600,160]),synthetic_observation=root+'/inputs/owned_observation.json',hand_geometry_oracles=dict(blank_small_unrotated=[120,167],blank_small_rotated=[167,120],Letter=[1020,1320],known_text_ink_bounds=[110,90,850,190]),copied_PDF_bytes_unchanged=True,new_PDF_authoring=False,source_document_APIs=0,new_view_image_calls=0))
io.storage();print('E1089 unchanged prior ownedPDF copies, hand-known synthetic PNG/record and exact2MiB boundary fixture prepared; no source PDF/font/render/view API.')
