from pathlib import Path
import sys,math
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E549_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E549_output_binding.json')['bindings']);verify_bindings(load('data/metadata/E549_native_input_binding.json')['bindings']);source=load('data/metadata/E547_pair_input_binding.json')['selected_path'];rows=load('results/E549/v1/box_contrasts.json');checked=0
with Image.open(source) as image:
    image.seek(0);image.load();assert image.mode=='RGB';pixels=image.load();w,h=image.size
    for meta,row in zip(p['fixed_rows'],rows):
        assert meta['annotation_id']==row['annotation_id'];x0,y0,x1,y1=meta['result']['containing_pixel_box'];expected={'H_MINUS_Y':[x0,y0,x1,y1],'UNFLIPPED_Y':[x0,h-y1,x1,h-y0],'MIRROR_X':[w-x1,y0,w-x0,y1],'MIRROR_X_UNFLIPPED_Y':[w-x1,h-y1,w-x0,h-y0]}
        for name,box in expected.items():
            v=row['routes'][name];bx,by,ex,ey=box;dx,dy=ex-bx,ey-by;outer=[bx-dx,by-dy,ex+dx,ey+dy]
            ready=0<=outer[0]<outer[2]<=w and 0<=outer[1]<outer[3]<=h
            if not ready:assert v['status']=='REFUSED_GEOMETRY';continue
            assert v['status']=='MEASURED' and v['core_box']==box and v['outer_box']==outer;core=moat=cn=mn=0
            for y in range(outer[1],outer[3]):
                for x in range(outer[0],outer[2]):
                    r,g,b=pixels[x,y];value=77*r+150*g+29*b
                    if bx<=x<ex and by<=y<ey:core+=value;cn+=1
                    else:moat+=value;mn+=1
                    checked+=1
            assert (core,moat,cn,mn)==(v['core_sum'],v['moat_sum'],v['core_pixels'],v['moat_pixels']) and abs(v['moat_minus_core_gray']-(moat/mn-core/cn)/256)<1e-12
s=load('results/E549/v1/summary.json');complete=all(v['status']=='MEASURED' for row in rows for v in row['routes'].values());assert len(rows)==len(p['fixed_rows'])==15
if complete:
    means={name:math.fsum(row['routes'][name]['moat_minus_core_gray'] for row in rows)/15 for name in rows[0]['routes']};assert all(abs(means[name]-s['route_means'][name])<1e-12 for name in means);wins=sum(row['routes']['H_MINUS_Y']['moat_minus_core_gray']>row['routes']['UNFLIPPED_Y']['moat_minus_core_gray'] for row in rows);assert wins==s['H_minus_y_strict_paired_wins'] and s['P1']==all(means['H_MINUS_Y']>v for k,v in means.items() if k!='H_MINUS_Y') and s['P2']==(wins>=12)
else:assert s['P1']==s['P2']=='NOT_EVALUATED'
dump(Path('results/E549/v1/independent_scalar_contrast_audit.json'),dict(status='pass',pixels_checked=checked,independent_scalar_geometry_and_RGB_sums=True,production_measurement_imported=False,shared_Pillow_decoder_disclosed=True,no_manual_view=True))
