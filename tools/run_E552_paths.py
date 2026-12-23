from pathlib import Path
from datetime import datetime,timezone
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image,ImageDraw
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.minimax_pixel_path import darkest_seed,minimax_path
from src.imaging.box_moat_contrast import luma
from src.imaging.exact_tiff_crop import save_verified_png
p=load('data/metadata/E552_preregistration.json');verify_bindings(p['bindings']);assert load('results/E552/qualification/summary.json')['status']=='pass';verify_bindings(load('data/metadata/E552_qualification_output_binding.json')['bindings']);out=Path('results/E552/v1');out.mkdir(parents=True,exist_ok=False);rows=[];images=[]
for source in p['sources']:
    with Image.open(source['path']) as image:image.load();assert image.mode=='RGB' and list(image.size)==source['dimensions'];original=image.copy()
    a=np.asarray(original);cost=luma(a);h,w=cost.shape;boxes=dict(U=[w//4,0,(3*w+3)//4,(9*h+19)//20],L=[0,3*h//5,(7*w+19)//20,h],R=[13*w//20,3*h//5,w,h]);seeds={name:darkest_seed(cost,box) for name,box in boxes.items()};paths={};deltas={}
    for c in [4,8]:
        paths[str(c)]={name:minimax_path(cost,seeds[left]['point'],seeds[right]['point'],c) for name,left,right in [('UL','U','L'),('LR','L','R')]};deltas[str(c)]=(paths[str(c)]['UL']['bottleneck']-paths[str(c)]['LR']['bottleneck'])/256
    native=cost.astype('<u2');raw=out/(source['annotation_id']+'_integer_luma.npy')
    with raw.open('xb') as file:np.save(file,native,allow_pickle=False)
    rows.append(dict(annotation_id=source['annotation_id'],source=source,seeds=seeds,paths=paths,deltas_gray=deltas,luma_path=raw.as_posix(),luma_decoded_uint16_SHA256=hashlib.sha256(native.tobytes()).hexdigest(),no_mask_or_intensity_adjustment=True))
    displayed=Image.fromarray(np.repeat(np.repeat(a,4,axis=0),4,axis=1));diagram=displayed.copy();draw=ImageDraw.Draw(diagram)
    for c,pair,color in [(4,'UL','blue'),(4,'LR','green'),(8,'UL','red'),(8,'LR','magenta')]:draw.line([(4*x+2,4*y+2) for x,y in paths[str(c)][pair]['path']],fill=color,width=2)
    for name,seed in seeds.items():
        x,y=seed['point'];draw.ellipse((4*x-1,4*y-1,4*x+5,4*y+5),fill='yellow',outline='black');draw.text((4*x+5,max(0,4*y-10)),name,fill='black',stroke_width=1,stroke_fill='white')
    images.append((source['annotation_id'],displayed,diagram))
width=max(2*image.width+20 for _,image,_ in images);height=sum(image.height+40 for _,image,_ in images);sheet=Image.new('RGB',(width,height),'white');draw=ImageDraw.Draw(sheet);positions=[];y=0
for identity,original,diagram in images:
    draw.text((0,y+2),'annotation '+identity+' RAW4x | DERIVED seeds/minimax routes, NOT traced ink',fill='black');sheet.paste(original,(0,y+40));sheet.paste(diagram,(original.width+20,y+40));positions.append(dict(annotation_id=identity,raw_display_box=[0,y+40,original.width,y+40+original.height],diagnostic_box=[original.width+20,y+40,2*original.width+20,y+40+original.height]));y+=original.height+40
receipt=save_verified_png(sheet,out/'fixed_seed_and_path_sheet.png');dump(out/'native_paths.json',dict(status='COMPLETE_PIXEL_GRAPH_COMPUTATION_NOT_PIGMENT_TRUTH',rows=rows,display=dict(image=receipt,placements=positions,legend='blueUL4,greenLR4,redUL8,magentaLR8,yellowseeds; overlays are computational routes, not stroke reconstructions'),manual_views_so_far=0))
target=Path('data/metadata/E552_native_processing_exposure.json');assert not target.exists();dump(target,dict(utc=datetime.now(timezone.utc).isoformat(),original_TRAIN_group='f1',reused_E550_core_ids=['1601','1602','1603'],no_new_source_or_category_or_native_text_read=True,new_manual_views=0,only_local_pixel_graph_computation=True))
