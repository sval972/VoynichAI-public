"""Explicit frame-zero policy for simple halving TIFF pyramids, not page selection."""
from pathlib import Path
from PIL import Image
import hashlib
from src.imaging.exact_tiff_crop import ROOT,validate_box


def classify(frames,width,height,max_frames=32):
    if not frames or len(frames)>max_frames:return dict(status='REFUSED_FRAME_COUNT',selected_frame=None)
    if (frames[0]['width'],frames[0]['height'])!=(width,height):return dict(status='REFUSED_BASE_DIMENSIONS',selected_frame=None)
    missing=[]
    for index,frame in enumerate(frames):
        if frame['frame']!=index or type(frame['width']) is not int or type(frame['height']) is not int or min(frame['width'],frame['height'])<1:return dict(status='REFUSED_FRAME_METADATA',selected_frame=None)
        if frame['orientation'] not in [None,1] or frame['mode'] not in ['L','RGB'] or not frame['bits'] or any(v!=8 for v in frame['bits']):return dict(status='REFUSED_FRAME_ENCODING',selected_frame=None)
        if len(frame.get('subifds',[]))>32 or any(type(offset) is not int or offset<1 for offset in frame.get('subifds',[])):return dict(status='REFUSED_SUBIFD_METADATA_BOUND',selected_frame=None)
        if index==0:
            if frame['subfile_type'] not in [None,0]:return dict(status='REFUSED_BASE_SUBFILE_TYPE',selected_frame=None)
        else:
            previous=frames[index-1];allowed_w={max(1,previous['width']//2),max(1,(previous['width']+1)//2)};allowed_h={max(1,previous['height']//2),max(1,(previous['height']+1)//2)}
            if frame['width'] not in allowed_w or frame['height'] not in allowed_h or (frame['width'],frame['height'])==(previous['width'],previous['height']):return dict(status='REFUSED_NONHALVING_OR_REPEATED_LEVEL',selected_frame=None)
            if frame['subfile_type'] not in [None,1]:return dict(status='REFUSED_NONREDUCED_SUBFILE_TYPE',selected_frame=None)
            if frame['mode']!=frames[0]['mode']:return dict(status='REFUSED_CHANGED_LEVEL_MODE',selected_frame=None)
            if frame['subfile_type'] is None:missing.append(index)
    return dict(status='QUALIFIED_FIXED_FRAME_ZERO_CANDIDATE',selected_frame=0,main_IFDs=len(frames),missing_reduced_flags=missing,SubIFDs_not_followed_or_decoded=True,physical_folio_frame_glyph_roles_unverified=True)


def inspect(path,width,height,max_frames=32):
    frames=[]
    with Image.open(path) as image:
        if image.format!='TIFF':return dict(status='REFUSED_NOT_TIFF',selected_frame=None,frames=[],pixels_loaded=False)
        for index in range(max_frames+1):
            try:image.seek(index)
            except EOFError:break
            if index==max_frames:return dict(status='REFUSED_FRAME_COUNT',selected_frame=None,frames=frames,pixels_loaded=False)
            tags=image.tag_v2;sub=tags.get(330);offsets=[] if sub is None else list(sub) if isinstance(sub,(tuple,list)) else [sub];frames.append(dict(frame=index,width=tags.get(256),height=tags.get(257),reported_width=image.width,reported_height=image.height,mode=image.mode,bits=list(tags.get(258,())),orientation=tags.get(274),subfile_type=tags.get(254),subifds=offsets))
    return dict(**classify(frames,width,height,max_frames),frames=frames,pixels_loaded=False)


def crop_frame_zero(path,width,height,box,max_pixels=50000000):
    path=Path(path);assert path.resolve().is_relative_to(ROOT);box=validate_box(box,width,height);header=inspect(path,width,height)
    if header['status']!='QUALIFIED_FIXED_FRAME_ZERO_CANDIDATE':return None,dict(status='REFUSED_BASE_POLICY',header=header,pixels_loaded=False)
    if type(max_pixels) is not int or max_pixels<1:raise ValueError('Positive integer pixel bound required')
    if width*height>max_pixels:return None,dict(status='REFUSED_BASE_PIXEL_BOUND',header=header,pixels_loaded=False)
    with Image.open(path) as image:
        image.seek(0);image.load();assert image.size==(width,height);crop=image.crop(box)
    return crop,dict(status='EXACT_FIXED_FRAME_ZERO_CROP_CANDIDATE',header=header,selected_frame=0,box=list(box),output_size=list(crop.size),mode=crop.mode,decoded_SHA256=hashlib.sha256(crop.tobytes()).hexdigest(),pixels_loaded=True,other_main_IFD_pixels_loaded=False,SubIFDs_loaded=False,no_scale_rotate_clip=True,physical_frame_unverified=True)
