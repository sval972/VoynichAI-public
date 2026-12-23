"""Exact partitions of supplied annotation support, not contour repair."""
import numbers
import numpy as np


def checked_box(box, shape):
    if len(shape)!=2 or any(not isinstance(v,numbers.Integral) or isinstance(v,(bool,np.bool_)) for v in shape) or min(shape)<=0 or max(shape)>20000 or int(shape[0])*int(shape[1])>100000000:
        raise ValueError('bounded positive integer frame required')
    if len(box)!=4 or any(not isinstance(v,numbers.Integral) or isinstance(v,(bool,np.bool_)) for v in box):
        raise ValueError('four integer source-box coordinates required')
    x0,y0,x1,y1=map(int,box)
    if not 0<=x0<x1<=shape[1] or not 0<=y0<y1<=shape[0]:
        raise ValueError('positive contained source box required')
    return x0,y0,x1,y1


def checked_mask(mask, box):
    a=np.asarray(mask)
    if a.dtype!=np.bool_ or a.ndim!=2 or a.shape!=(box[3]-box[1],box[2]-box[0]):
        raise ValueError('literal Boolean mask matching source box required')
    return a


def source_coverage(box_masks,frame_shape):
    if not 1<=len(box_masks)<=500:
        raise ValueError('one to500 supplied masks required')
    if len(frame_shape)!=2:
        raise ValueError('two frame dimensions required')
    # Check frame before allocating; individual boxes are checked below.
    checked_box((0,0,int(frame_shape[1]),int(frame_shape[0])),frame_shape)
    result=np.zeros(frame_shape,dtype=np.uint16)
    for box,mask in box_masks:
        x0,y0,x1,y1=checked_box(box,frame_shape);a=checked_mask(mask,(x0,y0,x1,y1))
        result[y0:y1,x0:x1]+=a.astype(np.uint16)
    return result


def partition_support(mask,box,coverage):
    counts=np.asarray(coverage)
    if counts.ndim!=2 or counts.dtype!=np.uint16 or int(counts.max(initial=0))>500:
        raise ValueError('bounded literal uint16 supplied-mask counts required')
    x0,y0,x1,y1=checked_box(box,counts.shape);a=checked_mask(mask,(x0,y0,x1,y1));local=counts[y0:y1,x0:x1]
    if np.any(a&(local==0)):
        raise ValueError('original mask must be included in supplied coverage')
    unique=a&(local==1);ambiguous=a&(local>1)
    assert not np.any(unique&ambiguous) and np.array_equal(unique|ambiguous,a)
    return unique,ambiguous
