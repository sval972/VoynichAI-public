"""Deterministic unresampled source-pixel partitions for a bounded reading scope."""
def quadrant_boxes(width,height):
    if type(width) is not int or type(height) is not int or min(width,height)<2:
        raise ValueError('Integer dimensions >=2 required')
    x,y=width//2,height//2
    return [('upper_left',(0,0,x,y)),('upper_right',(x,0,width,y)),
            ('lower_left',(0,y,x,height)),('lower_right',(x,y,width,height))]
