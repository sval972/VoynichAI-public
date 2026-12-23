"""Operational connected ink components; no glyph or semantic interpretation."""
from collections import deque

def gray_pixel(rgb):
    if len(rgb)!=3 or any(type(c) is not int or not 0<=c<=255 for c in rgb):raise ValueError('RGB must be three bounded integers')
    return (299*rgb[0]+587*rgb[1]+114*rgb[2]+500)//1000

def components(mask,width,height,connectivity=8,max_pixels=200000,max_foreground=100000,max_components=30000):
    if type(width) is not int or type(height) is not int or width<0 or height<0:raise ValueError('nonnegative integer geometry required')
    if type(connectivity) is not int or connectivity not in (4,8):raise ValueError('connectivity4or8 required')
    if any(type(c) is not int or c<1 for c in (max_pixels,max_foreground,max_components)):raise ValueError('positive integer caps required')
    if not isinstance(mask,(bytes,bytearray)) or len(mask)!=width*height or any(v not in (0,1) for v in mask):raise ValueError('exact bounded binary mask required')
    if width*height>max_pixels or sum(mask)>max_foreground:raise RuntimeError('pixel/foreground cap exceeded')
    offsets=((-1,0),(1,0),(0,-1),(0,1))
    if connectivity==8:offsets+=((-1,-1),(-1,1),(1,-1),(1,1))
    seen=bytearray(len(mask));out=[]
    for seed,value in enumerate(mask):
        if not value or seen[seed]:continue
        if len(out)>=max_components:raise RuntimeError('component cap exceeded')
        queue=deque([seed]);seen[seed]=1;pixels=[]
        while queue:
            at=queue.popleft();pixels.append(at);x,y=at%width,at//width
            for dx,dy in offsets:
                xx,yy=x+dx,y+dy
                if 0<=xx<width and 0<=yy<height:
                    j=yy*width+xx
                    if mask[j] and not seen[j]:seen[j]=1;queue.append(j)
        pixels.sort();xs=[i%width for i in pixels];ys=[i//width for i in pixels]
        out.append(dict(area=len(pixels),bbox=[min(xs),min(ys),max(xs)+1,max(ys)+1],pixels=pixels))
    return sorted(out,key=lambda c:(c['bbox'],c['area'],c['pixels']))

def retain_counts(comps,min_area=12):
    if type(min_area) is not int or min_area<1:raise ValueError('positive integer area threshold required')
    return dict(all_component_count=len(comps),filtered_component_count=sum(c['area']>=min_area for c in comps),small_component_count=sum(c['area']<min_area for c in comps),foreground_pixels=sum(c['area'] for c in comps),all_components=comps)
