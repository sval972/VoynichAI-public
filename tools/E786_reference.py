import math
def reference_window(pages):
    if not isinstance(pages,list) or not all(type(x)==int for x in pages) or len(pages)!=25 or len(set(pages))!=25 or pages!=sorted(pages) or set(pages)!=set(range(317,342)):raise ValueError('window')
    return (pages[0],pages[-1])
def dimensions(w,h,angle,scale):
    if isinstance(w,bool) or isinstance(h,bool) or not isinstance(w,(int,float)) or not isinstance(h,(int,float)) or min(w,h)<=0 or not math.isfinite(w) or not math.isfinite(h):raise ValueError('box')
    if type(angle)!=int or angle%90!=0 or type(scale) not in [int,float] or scale!=1:raise ValueError('angle/scale')
    out=[math.ceil(w*3),math.ceil(h*3)]
    if angle%180:out.reverse()
    if math.prod(out)>20000000:raise ValueError('cap')
    return out
