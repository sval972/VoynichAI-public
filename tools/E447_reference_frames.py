"""Fixed regional frame selection and working derivatives, no glyph labels."""
from fractions import Fraction as F
import math
import numpy as np
from PIL import Image,ImageOps
from src.imaging.annotation_frame_map import selected_transform,forward
from tools.E443_fixed_projection import edge_matrix,project
from tools.E442_image_frames import working_size

def regional_plan(csv_text,center_matrix,reference_size=(3600,3551),target_size=(7925,7268),margin=200):
    if type(margin) is not int or margin<0:raise ValueError('Nonnegative integer margin required')
    w,h=reference_size;t=selected_transform(csv_text,1)
    v=[forward(p,t) for p in [[0,0],[w,0],[w,h],[0,h]]]
    points=project(v,edge_matrix(center_matrix))
    lo=[min(p[k] for p in points) for k in [0,1]];hi=[max(p[k] for p in points) for k in [0,1]]
    box=[math.floor(lo[0])-margin,math.floor(lo[1])-margin,math.ceil(hi[0])+margin,math.ceil(hi[1])+margin]
    if box[0]<0 or box[1]<0 or box[2]>target_size[0] or box[3]>target_size[1]:raise ValueError('Unclipped context must fit target')
    return dict(nominal_projected_corners_fraction=[[str(x) for x in p] for p in points],box=box,margin_target_pixels=margin,size=[box[2]-box[0],box[3]-box[1]],selection_nominal_only_not_physical_truth=True)

def preprocess(image,maximum=1536,inverted=False):
    if image.mode!='RGB':raise ValueError('RGB original required')
    gray=image.convert('L')
    if inverted:gray=ImageOps.invert(gray)
    size=working_size(image.size,maximum)
    if size!=image.size:gray=gray.resize(size,Image.Resampling.LANCZOS)
    return np.asarray(gray).copy()
