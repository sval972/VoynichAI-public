"""Exact scientific contact-sheet placement; labels/padding are derived pixels."""
from PIL import Image,ImageDraw
import numpy as np

def make_sheet(entries):
    if not 1<=len(entries)<=5:raise ValueError('One to five fixed entries required')
    placements=[];y=0;width=1
    for entry in entries:
        core=entry['core'];context=entry.get('context')
        if core.mode!='RGB' or (context is not None and context.mode!='RGB'):raise ValueError('RGB required')
        cw,ch=(context.size if context is not None else (1,1));dx=20+cw;rowheight=max(ch,4*core.height)+24;width=max(width,dx+4*core.width+10)
        placements.append(dict(annotation_id=entry['annotation_id'],row_y=y,context_box=None if context is None else [0,y+24,cw,y+24+ch],display_box=[dx,y+24,dx+4*core.width,y+24+4*core.height]));y+=rowheight
    sheet=Image.new('RGB',(width,y),'white');draw=ImageDraw.Draw(sheet)
    for entry,place in zip(entries,placements):
        draw.text((0,place['row_y']+2),'annotation '+entry['annotation_id']+(' CONTEXT_REFUSED' if entry.get('context') is None else ''),fill='black')
        if entry.get('context') is not None:sheet.paste(entry['context'],tuple(place['context_box'][:2]))
        a=np.asarray(entry['core']);display=np.repeat(np.repeat(a,4,axis=0),4,axis=1);sheet.paste(Image.fromarray(display),tuple(place['display_box'][:2]))
    return sheet,placements
