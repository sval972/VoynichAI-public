"""Four mechanically fixed crops; total central overlap approximately 5%."""
def quadrant_boxes(width,height):
    if not isinstance(width,int) or not isinstance(height,int) or min(width,height)<2:
        raise ValueError('Integer dimensions >=2 required')
    x,y=width//2,height//2
    # Half the overlap on each side; no image-content-dependent adjustment.
    rx,ry=width//40,height//40
    return [('top_left',(0,0,x+rx,y+ry)),('top_right',(x-rx,0,width,y+ry)),
            ('bottom_left',(0,y-ry,x+rx,height)),('bottom_right',(x-rx,y-ry,width,height))]
