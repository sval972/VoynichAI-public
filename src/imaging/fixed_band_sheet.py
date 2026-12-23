"""Fixed ordered band panels; refused sources receive a blank, labeled placeholder."""
import numpy as np
from PIL import Image,ImageDraw
def make_sheet(entries,factor,title):
    if len(entries)!=3 or factor not in {1,2}:raise ValueError('Three fixed ordered entries, factor1or2 required')
    panels=[]
    for entry in entries:
        raw=entry['view']
        if raw is None:panels.append(None);continue
        if raw.dtype!=np.uint8 or raw.ndim!=2 or not raw.size:raise ValueError('Nonempty uint8 plane required')
        panels.append(np.repeat(np.repeat(np.rot90(raw,-1),factor,0),factor,1))
    valid=[p for p in panels if p is not None]
    if not valid:raise ValueError('No admitted data panels')
    cell=max(p.shape[1] for p in valid)+20;height=max(p.shape[0] for p in valid);sheet=Image.new('RGB',(3*cell,height+44),'white');draw=ImageDraw.Draw(sheet);draw.text((0,0),title,fill='black');placements=[]
    for i,(entry,panel) in enumerate(zip(entries,panels)):
        x=i*cell;draw.text((x,20),entry['label'],fill='black' if panel is not None else 'darkred');box=None
        if panel is not None:box=[x,44,x+panel.shape[1],44+panel.shape[0]];sheet.paste(Image.fromarray(panel).convert('RGB'),(x,44))
        placements.append(dict(label=entry['label'],panel_box=box,cell_box=[x,44,x+cell,height+44],admitted=panel is not None,factor=factor,rotation='EXACT_CW90',no_resampling_or_overlay=True))
    return sheet,placements
