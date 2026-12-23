"""One target recipe stage, exact RGB->gray; unchanged source pixels preserved."""
import numpy as np
import cv2
from PIL import Image
from tools.E442_image_frames import working_size
from src.imaging.documented_uv_style import plate,jpeg85

def preprocess(image,maximum=1536,reference=True):
    if image.mode!='RGB':raise ValueError('RGB original required')
    if reference:gray=image.convert('L')
    else:
        # Original script imread is BGR; RGB2GRAY here gives the identical channel weights.
        raw=cv2.cvtColor(np.asarray(image),cv2.COLOR_RGB2GRAY)
        processed,_=jpeg85(plate(raw));gray=Image.fromarray(processed)
    size=working_size(image.size,maximum)
    if size!=image.size:gray=gray.resize(size,Image.Resampling.LANCZOS)
    return np.asarray(gray).copy()
