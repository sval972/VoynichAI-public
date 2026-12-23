from pathlib import Path
import sys,math,hashlib
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E548_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E548_stage_A_observation_freeze.json')['bindings']);verify_bindings(load('data/metadata/E548_stage_B_observation_freeze.json')['bindings']);verify_bindings(load('data/metadata/E548_native_view_input_binding.json')['bindings']);rows=load('results/E548/v1/prepared_crops.json')['routes'];obs=load('data/metadata/E548_coordinate_observations.json');full=load('data/metadata/E548_full_view_observation.json');assert full['views']==1 and len(rows)==2 and len(obs['routes'])==2
meta=load('results/E530/v2/frozen_first_future_raster_candidate.json')['candidates'][0];x0,y0,x1,y1=meta['source_bbox'];w,h=p['dimensions'];expected={'H_MINUS_Y':[math.floor(x0),math.floor(h-y1),math.ceil(x1),math.ceil(h-y0)],'UNFLIPPED_Y':[math.floor(x0),math.floor(y0),math.ceil(x1),math.ceil(y1)]};source=load('data/metadata/E547_pair_input_binding.json')['selected_path'];checked=0
with Image.open(source) as image:
    image.seek(0);image.load();assert image.size==(w,h) and image.mode=='RGB';pixels=image.load()
    for row,record in zip(rows,obs['routes']):
        name=row['identity'];assert record['identity']==name and record['manual_views']==2;box=expected[name];assert row['core_box']==box;dx,dy=box[2]-box[0],box[3]-box[1];outer=[box[0]-2*dx,box[1]-dy,box[2]+2*dx,box[3]+dy];assert outer==row['context_box']
        for kind,region in [('core',box),('context',outer)]:
            r=row[kind];assert sha(r['path'])==r['file_SHA256']
            with Image.open(r['path']) as crop:
                crop.load();assert crop.format=='PNG' and crop.mode=='RGB' and crop.size==(region[2]-region[0],region[3]-region[1]);cp=crop.load();assert hashlib.sha256(crop.tobytes()).hexdigest()==r['decoded_SHA256']
                for y in range(crop.height):
                    for x in range(crop.width):assert cp[x,y]==pixels[x+region[0],y+region[1]];checked+=1
        with Image.open(row['core']['path']) as core,Image.open(row['core_display']['path']) as display:
            core.load();display.load();assert display.size==(4*core.width,4*core.height) and display.mode==core.mode=='RGB';cp=core.load();dp=display.load()
            for y in range(display.height):
                for x in range(display.width):assert dp[x,y]==cp[x//4,y//4];checked+=1
            assert sha(row['core_display']['path'])==row['core_display']['file_SHA256']
assert sum(r['manual_views'] for r in obs['routes'])+full['views']==5
dump(Path('results/E548/v1/independent_pixel_geometry_exposure_audit.json'),dict(status='pass',derived_pixels_checked=checked,core_boxes_independently_derived_from_raw_annotation=True,source_decoder_shared_Pillow=True,production_crop_and_repeat_imported=False,manual_views=5,human_visual_judgment_not_independently_validated=True,no_transcription_or_language_inference=True))
