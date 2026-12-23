"""Working derivatives for image geometry; raw pixels are preserved separately."""
from PIL import Image
import numpy as np
def working_size(size,maximum=1536):
    if len(size)!=2 or any(type(v) is not int or v<=0 for v in size) or type(maximum) is not int or maximum<=0:raise ValueError('Positive integer dimensions required')
    w,h=size;longest=max(size)
    return (w,h) if longest<=maximum else (max(1,w*maximum//longest),max(1,h*maximum//longest))
def preprocess(image,maximum=1536):
    if image.mode!='RGB':raise ValueError('Frozen sources require original RGB mode')
    size=working_size(image.size,maximum);gray=image.convert('L')
    if size!=image.size:gray=gray.resize(size,Image.Resampling.LANCZOS)
    return np.asarray(gray).copy()
