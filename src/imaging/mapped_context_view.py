"""Conservative mapped pixel-edge bounds and fixed, explicitly derived displays."""
import math
import numpy as np
from PIL import Image,ImageDraw
from src.imaging.affine_frame_registration import apply

def enclosing_box(box,matrix,width,height):
    if len(box)!=4 or any(type(v) is not int for v in box) or not(0<=box[0]<box[2] and 0<=box[1]<box[3]):raise ValueError('Ordered nonnegative integer source box required')
    x0,y0,x1,y1=box;edges=np.array([[x0-.5,y0-.5],[x1-.5,y0-.5],[x1-.5,y1-.5],[x0-.5,y1-.5]],dtype=float);quad=apply(matrix,edges);bounds=[float(quad[:,0].min()+.5),float(quad[:,1].min()+.5),float(quad[:,0].max()+.5),float(quad[:,1].max()+.5)];outer=[math.floor(bounds[0]),math.floor(bounds[1]),math.ceil(bounds[2]),math.ceil(bounds[3])]
    if not(0<=outer[0]<outer[2]<=width and 0<=outer[1]<outer[3]<=height):raise ValueError('Mapped box leaves image; no clipping')
    return dict(source_box=box,mapped_pixel_edge_quad=quad.tolist(),continuous_pixel_index_bounds=bounds,containing_pixel_box=outer,no_mask_resampling_or_clipping=True)

def fixed_interval(pixels,low,high):
    if pixels.dtype!=np.uint16 or pixels.ndim!=2 or not pixels.size or type(low) is not int or type(high) is not int or not 0<=low<high<=65535:raise ValueError('uint16 plane and fixed integer interval required')
    a=np.clip(pixels,low,high).astype(np.uint32);return ((a-low)*255//(high-low)).astype(np.uint8)

def compare_sheet(source,optical,source_factor,optical_factor,title):
    if source.mode!='RGB' or optical.dtype!=np.uint8 or optical.ndim!=2 or source_factor not in {2,4} or optical_factor not in {1,2}:raise ValueError('Fixed display inputs required')
    left=np.repeat(np.repeat(np.asarray(source),source_factor,0),source_factor,1);upright=np.rot90(optical,-1).copy();right=np.repeat(np.repeat(upright,optical_factor,0),optical_factor,1);x=left.shape[1]+20;sheet=Image.new('RGB',(x+right.shape[1],max(left.shape[0],right.shape[0])+44),'white');draw=ImageDraw.Draw(sheet);draw.text((0,0),title,fill='black');draw.text((0,20),'Annotation RGB / '+str(source_factor)+'x nearest',fill='black');draw.text((x,20),'Raw optical / fixed tone / CW90 / '+str(optical_factor)+'x nearest',fill='black');sheet.paste(Image.fromarray(left),(0,44));sheet.paste(Image.fromarray(right).convert('RGB'),(x,44));return sheet,dict(source_display_box=[0,44,left.shape[1],44+left.shape[0]],optical_display_box=[x,44,x+right.shape[1],44+right.shape[0]],source_factor=source_factor,optical_factor=optical_factor,optical_rotation='EXACT_CLOCKWISE_QUARTER_TURN_ARRAY_PERMUTATION',no_affine_resampling_or_overlay=True)
