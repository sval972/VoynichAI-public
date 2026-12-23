"""Lossless derived crops of qualified decoded TIFF pixels; frame still a hypothesis."""
from pathlib import Path
import hashlib
from PIL import Image
from src.imaging.raster_metadata_gate_v2 import inspect_tiff_header

ROOT=Path(__file__).resolve().parents[2]


def validate_box(box,width,height):
    if type(width) is not int or type(height) is not int or min(width,height)<1 or len(box)!=4 or any(type(v) is not int for v in box):
        raise ValueError('Exact positive dimensions and integer half-open box required')
    x0,y0,x1,y1=box
    if not 0<=x0<x1<=width or not 0<=y0<y1<=height:raise ValueError('Box must lie within raster; no clipping')
    return tuple(box)


def context_box(box,width,height):
    x0,y0,x1,y1=validate_box(box,width,height);w,h=x1-x0,y1-y0
    result=(x0-2*w,y0-h,x1+2*w,y1+h)
    return validate_box(result,width,height)


def crop_tiff(path,width,height,box,max_pixels=50000000):
    path=Path(path);assert path.resolve().is_relative_to(ROOT)
    box=validate_box(box,width,height)
    if type(max_pixels) is not int or max_pixels<1:raise ValueError('Positive integer pixel bound required')
    header=inspect_tiff_header(path,width,height)
    trace=dict(source_path=path.as_posix(),header=header,box=list(box),coordinate_convention='STORED_TOP_LEFT_HALF_OPEN',no_scale_rotate_clip_or_normalize=True,physical_frame_and_glyph_roles_unverified=True)
    if header['status']!='METADATA_MATCH_CANDIDATE_FRAME_UNVERIFIED':return None,dict(trace,status='REFUSED_HEADER_BEFORE_PIXEL_LOAD',pixels_loaded=False)
    if width*height>max_pixels:return None,dict(trace,status='REFUSED_PIXEL_BOUND_BEFORE_LOAD',pixels_loaded=False)
    with Image.open(path) as im:
        im.load();assert im.size==(width,height) and im.mode==header['mode'];crop=im.crop(box)
    return crop,dict(trace,status='EXACT_DECODED_PIXEL_CROP_CANDIDATE',pixels_loaded=True,output_size=list(crop.size),mode=crop.mode,decoded_crop_SHA256=hashlib.sha256(crop.tobytes()).hexdigest(),decoder='Pillow TIFF; raw compressed bytes unchanged')


def save_verified_png(image,path):
    path=Path(path);assert path.resolve().is_relative_to(ROOT);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as file:image.save(file,format='PNG')
    with Image.open(path) as saved:
        saved.load();assert saved.size==image.size and saved.mode==image.mode and saved.tobytes()==image.tobytes()
    return dict(path=path.as_posix(),file_SHA256=hashlib.sha256(path.read_bytes()).hexdigest(),decoded_SHA256=hashlib.sha256(image.tobytes()).hexdigest(),mode=image.mode,size=list(image.size),lossless_roundtrip_checked=True)
