from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E550_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E550_native_input_binding.json')['bindings']);verify_bindings(load('data/metadata/E550_observation_freeze.json')['bindings']);prepared=load('results/E550/v1/prepared_inventory.json');rows=prepared['rows'];assert len(rows)==15;checked=0
with Image.open(prepared['source_path']) as frame:
    frame.seek(0);frame.load();fp=frame.load()
    for meta,row in zip(p['fixed_rows'],rows):
        assert meta['annotation_id']==row['annotation_id'] and meta['result']['containing_pixel_box']==row['core_box']
        for kind in ['core','context']:
            if kind not in row:assert kind=='context' and row['context_status']=='REFUSED_OUT_OF_FRAME';continue
            region=row[kind+'_box'];receipt=row[kind];assert sha(receipt['path'])==receipt['file_SHA256']
            with Image.open(receipt['path']) as crop:
                crop.load();assert crop.mode=='RGB' and crop.size==(region[2]-region[0],region[3]-region[1]);cp=crop.load()
                for y in range(crop.height):
                    for x in range(crop.width):assert cp[x,y]==fp[region[0]+x,region[1]+y];checked+=1
    for sheet in prepared['sheets']:
        assert sha(sheet['image']['path'])==sheet['image']['file_SHA256']
        with Image.open(sheet['image']['path']) as image:
            image.load();ip=image.load()
            for place in sheet['placements']:
                row=next(r for r in rows if r['annotation_id']==place['annotation_id']);box=row['core_box'];display=place['display_box'];assert display[2]-display[0]==4*(box[2]-box[0]) and display[3]-display[1]==4*(box[3]-box[1])
                for y in range(display[3]-display[1]):
                    for x in range(display[2]-display[0]):assert ip[display[0]+x,display[1]+y]==fp[box[0]+x//4,box[1]+y//4];checked+=1
                if place['context_box'] is not None:
                    dest=place['context_box'];source=row['context_box']
                    for y in range(dest[3]-dest[1]):
                        for x in range(dest[2]-dest[0]):assert ip[dest[0]+x,dest[1]+y]==fp[source[0]+x,source[1]+y];checked+=1
observed=load('data/metadata/E550_physical_observations.json');assert len(observed['rows'])==15 and observed['manual_views']==3 and [r['annotation_id'] for r in observed['rows']]==[r['annotation_id'] for r in rows]
dump(Path('results/E550/v1/independent_inventory_pixel_audit.json'),dict(status='pass',pixels_checked=checked,production_crop_repeat_or_contact_sheet_imported=False,source_codec_shared_Pillow=True,manual_views=3,visual_judgments_not_independently_validated=True,no_category_or_character_values=True))
