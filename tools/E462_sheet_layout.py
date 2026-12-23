"""Padding/repeat sheet construction; source pixels remain preserved separately."""
import numpy as np
from PIL import Image,ImageDraw
def layout(rows,panel_sizes):
    if not rows or len(panel_sizes)!=len(rows) or any(len(s)!=3 for s in panel_sizes):raise ValueError('Rows with three panel sizes required')
    if any(type(n) is not int or n<=0 for row in panel_sizes for pair in row for n in pair):raise ValueError('Positive integer image sizes required')
    widths=[max(s[i][0] for s in panel_sizes) for i in range(3)];height=max(pair[1] for s in panel_sizes for pair in s);stride=height+30;return dict(panel_widths=widths,panel_height=height,row_stride=stride,size=[sum(widths)+40,stride*len(rows)+10])
def sheet(rows,images,plan):
    if len(images)!=len(rows) or any(len(v)!=3 for v in images):raise ValueError('Three RGB panels per row required')
    canvas=Image.new('RGB',tuple(plan['size']),'white');draw=ImageDraw.Draw(canvas)
    for index,(label,panels) in enumerate(zip(rows,images)):
        top=10+index*plan['row_stride'];draw.text((10,top),'ID '+str(label),fill='black');x=10
        for arr,width in zip(panels,plan['panel_widths']):
            if arr.dtype!=np.uint8 or arr.ndim!=3 or arr.shape[2]!=3 or arr.shape[1]>width or arr.shape[0]>plan['panel_height']:raise ValueError('RGB panel must fit frozen geometry')
            canvas.paste(Image.fromarray(arr),(x,top+20));x+=width+10
    return canvas
