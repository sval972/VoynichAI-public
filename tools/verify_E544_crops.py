from pathlib import Path
from io import BytesIO
import sys,base64,hashlib,struct
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E544_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E544_output_binding_v1.json')['bindings']);o=Path('results/E544/v1');sources=load(o/'synthetic_TIFF_sources.json');rows=load(o/'complete_crop_matrix.json');assert len(sources)==64 and len(rows)==1600;seen=set();source_pixels={}
for source in sources:
    raw=base64.b64decode(source['TIFF_base64'],validate=True);assert hashlib.sha256(raw).hexdigest()==source['SHA256'];endian='<' if raw[:2]==b'II' else '>' if raw[:2]==b'MM' else None;assert endian and struct.unpack_from(endian+'H',raw,2)[0]==42;offset=struct.unpack_from(endian+'I',raw,4)[0];n=struct.unpack_from(endian+'H',raw,offset)[0];tags={}
    for i in range(n):
        pos=offset+2+i*12;tag,kind,count=struct.unpack_from(endian+'HHI',raw,pos)
        if tag not in [256,257,258,259,262,273,274,277,278,279,284]:continue
        assert kind in [3,4] and 0<count<=16;size=2 if kind==3 else 4;where=pos+8 if count*size<=4 else struct.unpack_from(endian+'I',raw,pos+8)[0];tags[tag]=struct.unpack_from(endian+('H' if kind==3 else 'I')*count,raw,where)
    w,h=source['width'],source['height'];channels=1 if source['mode']=='L' else 3;assert tags[256]==(w,) and tags[257]==(h,) and tags[259]==(1,) and tags[262]==((1,) if channels==1 else (2,)) and all(b==8 for b in tags[258]);assert tags.get(274,(None,))[0]==source['orientation'];assert len(tags[273])==len(tags[279])==1;start=tags[273][0];length=tags[279][0];pixels=raw[start:start+length];assert length==len(pixels)==w*h*channels
    expected=bytes(v for y in range(h) for x in range(w) for v in ([y*w+x] if channels==1 else [x,y,y*w+x]));assert pixels==expected;source_pixels[source['index']]=pixels
for row in rows:
    source=sources[row['source_index']];w,h=source['width'],source['height'];channels=1 if source['mode']=='L' else 3;x0,y0,x1,y1=row['box'];assert 0<=x0<x1<=w and 0<=y0<y1<=h;signature=(row['source_index'],x0,y0,x1,y1);assert signature not in seen;seen.add(signature);expected=bytes(v for y in range(y0,y1) for x in range(x0,x1) for v in ([y*w+x] if channels==1 else [x,y,y*w+x]));png=base64.b64decode(row['PNG_base64'],validate=True);assert hashlib.sha256(png).hexdigest()==row['saved']['file_SHA256'];trace=row['trace'];assert trace['status']=='EXACT_DECODED_PIXEL_CROP_CANDIDATE' and trace['box']==row['box'] and trace['output_size']==[x1-x0,y1-y0] and trace['decoded_crop_SHA256']==hashlib.sha256(expected).hexdigest() and trace['physical_frame_and_glyph_roles_unverified']
    with Image.open(BytesIO(png)) as image:assert image.mode==source['mode'] and image.size==(x1-x0,y1-y0) and image.tobytes()==expected
    assert row['saved']['decoded_SHA256']==hashlib.sha256(expected).hexdigest()
expected_count=sum((w*(w+1)//2)*(h*(h+1)//2)*4 for w in range(1,5) for h in range(1,5));assert len(seen)==expected_count==1600
dump(o/'independent_raw_strip_coordinate_audit.json',dict(status='pass',source_frames=64,integer_crops=1600,source_strip_bytes_directly_verified=True,no_production_crop_import=True,shared_Pillow_PNG_decoder_disclosed=True,no_native_source_or_manual_views=True))
