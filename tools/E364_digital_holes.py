"""Complementary-connectivity background holes; no glyph interpretation."""
from tools.E357_ink_components import components
def holes(mask,width,height,foreground_connectivity=8,max_pixels=200000):
    if type(width) is not int or type(height) is not int or width<0 or height<0:raise ValueError('nonnegative integer geometry required')
    if type(foreground_connectivity) is not int or foreground_connectivity not in (4,8):raise ValueError('foreground connectivity4or8 required')
    if not isinstance(mask,(bytes,bytearray)) or len(mask)!=width*height or any(v not in (0,1) for v in mask):raise ValueError('exact binary mask required')
    if type(max_pixels) is not int or max_pixels<1:raise ValueError('positive padded pixel cap required')
    pw,ph=width+2,height+2
    if pw*ph>max_pixels:raise RuntimeError('padded geometry cap exceeded')
    bg=bytearray([1])*(pw*ph)
    for y in range(height):
        for x in range(width):bg[(y+1)*pw+x+1]=1-mask[y*width+x]
    found=components(bg,pw,ph,12-foreground_connectivity,max_pixels,max_pixels,30000);out=[]
    for c in found:
        if c['bbox'][0]==0 or c['bbox'][1]==0 or c['bbox'][2]==pw or c['bbox'][3]==ph:continue
        p=sorted((q//pw-1)*width+q%pw-1 for q in c['pixels']);bbox=[v-1 for v in c['bbox']]
        assert len(p)==c['area'] and all(0<=q<width*height and mask[q]==0 for q in p)
        out.append(dict(area=len(p),bbox=bbox,pixels=p))
    return sorted(out,key=lambda c:(c['bbox'],c['area'],c['pixels']))
