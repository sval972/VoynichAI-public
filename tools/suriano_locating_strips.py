"""Narrow single-side location views; archive coordinates before loading the other side."""
import sys
from pathlib import Path
import json
from PIL import Image, ImageDraw
from tools.suriano_located_match import SIDES,load_page

def main(side):
    faces=list(dict.fromkeys(SIDES[side]))
    out=Image.new('RGB',(180*len(faces),740),'white')
    draw=ImageDraw.Draw(out)
    geometry={}
    for i,p in enumerate(faces):
        im,_=load_page('04',p)
        h,w=im.shape
        # Trim exterior and show only left-margin area with partial line onsets.
        # Select recto/verso search field identically by side of parchment.
        a,b=(.032,.255) if p.endswith('r') else (.065,.30)
        x0,y0,x1,y1=round(a*w),round(.04*h),round(b*w),round(.95*h)
        crop=Image.fromarray(im[y0:y1,x0:x1])
        crop.thumbnail((175,695))
        out.paste(crop,(180*i,25))
        draw.text((180*i,4),p,fill='black')
        geometry[p]=[x0,y0,x1,y1,crop.width,crop.height,i*180,25]
    out.save(f'tmp/suriano_filza4_{side}.png')
    Path(f'tmp/suriano_filza4_{side}.json').write_text(json.dumps(geometry))
if __name__=='__main__':
    main(sys.argv[1])

