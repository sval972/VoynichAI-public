"""One owned PNG decode and exact selected sample extraction, no transforms."""
from pathlib import Path
import json
from PIL import Image

def extract(path,rectangles,expected_size):
    with Image.open(path) as im:
        if im.format!='PNG' or im.mode not in ['L','RGB']:raise ValueError('UNSUPPORTED_SOURCE_FORMAT_OR_MODE')
        if list(im.size)!=expected_size or im.width*im.height>6000000:raise ValueError('SOURCE_DIMENSION_GATE')
        total=0
        for b in rectangles:
            if type(b)!=list or len(b)!=4 or any(type(v)!=int for v in b) or not (0<=b[0]<b[2]<=im.width and 0<=b[1]<b[3]<=im.height):raise ValueError('REGION_BOUNDS_GATE')
            n=(b[2]-b[0])*(b[3]-b[1]);total+=n
            if n>20000 or total>120000:raise ValueError('REGION_PIXEL_CAP')
        access=im.load();out=[]
        for b in rectangles:
            rows=[]
            for y in range(b[1],b[3]):
                row=[]
                for x in range(b[0],b[2]):
                    value=access[x,y];row.append(list(value) if im.mode=='RGB' else value)
                rows.append(row)
            out.append(dict(whole=b,mode=im.mode,pixels=rows))
        return dict(PNG_mode=im.mode,full_dimensions=list(im.size),full_PNG_decodes=1,selected_regions=len(out),selected_pixels=total,rasters=out)

def bounded_json(path,value,folder,cap=8388608):
    path=Path(path);folder=Path(folder);assert path.resolve().is_relative_to(folder.resolve())
    if type(cap)!=int or cap<=0:raise ValueError('cap')
    b=(json.dumps(value,indent=2,ensure_ascii=True)+'\n').encode('utf8')
    existing=sum(p.stat().st_size for p in folder.rglob('*') if p.is_file())
    if existing+len(b)>cap:raise ValueError('SOURCE_OUTPUT_CAP_BEFORE_WRITE')
    with path.open('xb') as f:f.write(b)
