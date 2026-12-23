"""Geometric cell membership and local/global parent links, not glyph labels."""
def ownership(component,width,height,edges):
    if type(width) is not int or type(height) is not int or width<1 or height<1:raise ValueError('positive integer whole-band geometry required')
    if len(edges)<2 or edges[0]!=0 or edges[-1]!=width or any(type(x) is not int for x in edges) or any(a>=b for a,b in zip(edges,edges[1:])):raise ValueError('strict contiguous full-width tiling required')
    pixels=component['pixels']
    if type(component['area']) is not int or component['area']!=len(pixels) or not pixels or len(set(pixels))!=len(pixels) or any(type(p) is not int or not 0<=p<width*height for p in pixels):raise ValueError('exact bounded distinct foreground membership required')
    counts=[0]*(len(edges)-1)
    for p in pixels:
        x=p%width
        for i,(a,b) in enumerate(zip(edges,edges[1:])):
            if a<=x<b:counts[i]+=1;break
    assert sum(counts)==component['area']
    majority=[i for i,n in enumerate(counts) if 2*n>component['area']]
    return dict(counts=counts,owner=majority[0] if len(majority)==1 else None,crosses_cell_boundary=sum(n>0 for n in counts)>1)

def parent_of_local(local,local_width,local_height,left,global_width,global_height,global_components):
    if any(type(v) is not int or v<1 for v in (local_width,local_height,global_width,global_height)):raise ValueError('positive integer local/global geometry required')
    if type(left) is not int or left<0 or left+local_width>global_width or local_height!=global_height:raise ValueError('local cell must tile whole-band geometry')
    if type(local['area']) is not int or len(local['pixels'])!=local['area'] or not local['pixels'] or len(set(local['pixels']))!=len(local['pixels']) or any(type(p) is not int or not 0<=p<local_width*local_height for p in local['pixels']):raise ValueError('valid complete local pixels required')
    lifted={p//local_width*global_width+left+p%local_width for p in local['pixels']}
    found=[i for i,g in enumerate(global_components) if lifted<=set(g['pixels'])]
    if len(found)!=1:raise ValueError('exactly one whole-band parent required')
    return found[0]
