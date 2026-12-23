"""E552 seed/path rules unchanged; wrapper for additional TRAIN transfer."""
import numpy as np
from PIL import Image,ImageDraw
from src.imaging.box_moat_contrast import luma
from src.imaging.minimax_pixel_path import darkest_seed,minimax_path

def seed_boxes(width,height):
    if type(width) is not int or type(height) is not int or min(width,height)<1:raise ValueError('Positive integer dimensions required')
    return dict(U=[width//4,0,(3*width+3)//4,(9*height+19)//20],L=[0,3*height//5,(7*width+19)//20,height],R=[13*width//20,3*height//5,width,height])

def compute(rgb):
    cost=luma(rgb);h,w=cost.shape;seeds={name:darkest_seed(cost,box) for name,box in seed_boxes(w,h).items()};paths={};deltas={}
    for c in [4,8]:
        paths[str(c)]={name:minimax_path(cost,seeds[left]['point'],seeds[right]['point'],c) for name,left,right in [('UL','U','L'),('LR','L','R')]};deltas[str(c)]=(paths[str(c)]['UL']['bottleneck']-paths[str(c)]['LR']['bottleneck'])/256
    return cost,dict(seeds=seeds,paths=paths,deltas_gray=deltas)

def contact_sheet(entries):
    if not 1<=len(entries)<=4:raise ValueError('One to four fixed cases per sheet')
    images=[]
    for entry in entries:
        a=np.asarray(entry['original']);assert a.dtype==np.uint8 and a.ndim==3 and a.shape[2]==3;raw=Image.fromarray(np.repeat(np.repeat(a,4,axis=0),4,axis=1));diagnostic=raw.copy();draw=ImageDraw.Draw(diagnostic)
        for c,pair,color in [(4,'UL','blue'),(4,'LR','green'),(8,'UL','red'),(8,'LR','magenta')]:draw.line([(4*x+2,4*y+2) for x,y in entry['result']['paths'][str(c)][pair]['path']],fill=color,width=2)
        for name,seed in entry['result']['seeds'].items():
            x,y=seed['point'];draw.ellipse((4*x-1,4*y-1,4*x+5,4*y+5),fill='yellow',outline='black');draw.text((4*x+5,max(0,4*y-10)),name,fill='black',stroke_width=1,stroke_fill='white')
        images.append((entry,raw,diagnostic))
    width=max(2*raw.width+20 for _,raw,_ in images);height=sum(raw.height+40 for _,raw,_ in images);sheet=Image.new('RGB',(width,height),'white');draw=ImageDraw.Draw(sheet);positions=[];y=0
    for entry,raw,diagnostic in images:
        draw.text((0,y+2),entry['page']+' annotation '+entry['annotation_id']+' RAW4x | DERIVED routes, NOT traced ink',fill='black');sheet.paste(raw,(0,y+40));sheet.paste(diagnostic,(raw.width+20,y+40));positions.append(dict(annotation_id=entry['annotation_id'],raw_display_box=[0,y+40,raw.width,y+40+raw.height],diagnostic_box=[raw.width+20,y+40,2*raw.width+20,y+40+raw.height]));y+=raw.height+40
    return sheet,positions
