"""Pixel-edge coordinates; strict in-bounds bilinear sampling, no border fill."""
import math
import numpy as np

def sample_oriented(rgb, origin, along, across, size):
    image = np.asarray(rgb)
    if image.dtype != np.uint8 or image.ndim != 3 or image.shape[2] != 3:
        raise ValueError('Expected uint8 RGB image')
    if len(size) != 2 or any(type(x) is not int or x <= 0 for x in size):
        raise ValueError('Expected positive integer width and height')
    vectors = np.asarray([origin, along, across], dtype=np.float64)
    if vectors.shape != (3,2) or not np.isfinite(vectors).all():
        raise ValueError('Expected finite coordinate pairs')
    a,n = vectors[1:]
    if abs(np.dot(a,a)-1) > 1e-12 or abs(np.dot(n,n)-1) > 1e-12 or abs(np.dot(a,n)) > 1e-12:
        raise ValueError('Expected orthonormal sampling axes')
    width,height = size
    rows,cols = np.indices((height,width),dtype=np.float64)
    xy = vectors[0] + (cols[...,None]+0.5)*a + (rows[...,None]+0.5)*n
    x,y = xy[...,0]-0.5,xy[...,1]-0.5
    ih,iw = image.shape[:2]
    if np.any(x < 0) or np.any(x > iw-1) or np.any(y < 0) or np.any(y > ih-1):
        raise ValueError('Sampling rectangle reaches outside pixel-center support')
    x0,y0 = np.floor(x).astype(np.int64),np.floor(y).astype(np.int64)
    x1,y1 = np.minimum(x0+1,iw-1),np.minimum(y0+1,ih-1)
    fx,fy = (x-x0)[...,None],(y-y0)[...,None]
    values = ((1-fx)*(1-fy)*image[y0,x0] + fx*(1-fy)*image[y0,x1]
              + (1-fx)*fy*image[y1,x0] + fx*fy*image[y1,x1])
    return dict(rgb_float64=values,source_edge_coordinates=xy)
