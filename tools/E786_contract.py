import math
def closed_window(pages):
    if type(pages) is not list or len(pages)!=25 or any(type(p) is not int for p in pages) or pages!=list(range(317,342)):raise ValueError('closed window')
    return (317,341)
def pixels(width,height,rotation,unit):
    if type(width) not in [int,float] or type(height) not in [int,float] or not math.isfinite(width) or not math.isfinite(height) or width<=0 or height<=0 or type(rotation) is not int or rotation%90 or type(unit) not in [int,float] or unit!=1:raise ValueError('geometry')
    w,h=(height,width) if rotation%360 in [90,270] else (width,height)
    shape=[math.ceil(w*3),math.ceil(h*3)]
    if shape[0]*shape[1]>20000000:raise ValueError('pixel cap')
    return shape
