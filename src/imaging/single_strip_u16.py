"""Conservative TIFF6 one-strip uint16 reader and fixed geometry-only contrast view."""
from pathlib import Path
import numpy as np
from PIL import Image
from src.imaging.bounded_classic_tiff_directory import inspect_prefix
from tools.E442_image_frames import working_size

def layout(prefix,file_size):
    h=inspect_prefix(prefix);f=h['fields']
    if h['status']!='FIRST_DIRECTORY_METADATA_PARSED' or h['next_IFD_offset']!=0:raise ValueError('Complete single-directory metadata required')
    def scalar(key,default=None):
        v=f.get(key,default)
        if v is None or len(v)!=1:raise ValueError('One explicit/default scalar required: '+key)
        return v[0]
    w=scalar('width');height=scalar('height');start=scalar('strip_offsets');count=scalar('strip_byte_counts');sample=scalar('sample_format',[1]);planar=scalar('planar_configuration',[1]);predictor=scalar('predictor',[1])
    if not(1<=w<=10000 and 1<=height<=10000 and w*height<=64000000):raise ValueError('Raster bound')
    if scalar('bits_per_sample')!=16 or scalar('samples_per_pixel')!=1 or scalar('compression')!=1 or scalar('photometric')!=1 or scalar('orientation')!=1 or scalar('rows_per_strip')<height or planar!=1 or predictor!=1 or sample!=1 or f.get('sub_IFDs'):raise ValueError('Unsupported declared frame layout')
    if count!=w*height*2 or start<h['IFD_offset']+2+12*h['entry_count']+4 or start+count!=file_size:raise ValueError('Exact one-strip byte extent required')
    if any(e['tag'] in {322,323,324,325} for e in h['entries']):raise ValueError('Tile metadata not supported')
    for e in h['entries']:
        if e['tag']==266 and int.from_bytes(bytes.fromhex(e['raw_entry_hex'])[8:10],h['byte_order'])!=1:raise ValueError('Nondefault fill order refused')
    return dict(width=w,height=height,strip_offset=start,strip_bytes=count,byte_order=h['byte_order'],sample_format_value=sample,sample_format_basis='EXPLICIT_TAG' if 'sample_format' in f else 'TIFF6_SECTION19_UNSIGNED_DEFAULT_EXPLICIT_REPRESENTATION_VIEW',planar_basis='EXPLICIT_TAG' if 'planar_configuration' in f else 'TIFF6_SINGLE_CHANNEL_DEFAULT',predictor_basis='EXPLICIT_TAG' if 'predictor' in f else 'TIFF6_NO_PREDICTION_DEFAULT')

def decode(path):
    path=Path(path)
    with path.open('rb') as f:prefix=f.read(65536)
    meta=layout(prefix,path.stat().st_size);dtype=np.dtype('<u2' if meta['byte_order']=='little' else '>u2');pixels=np.fromfile(path,dtype=dtype,count=meta['width']*meta['height'],offset=meta['strip_offset']).reshape(meta['height'],meta['width']).astype(np.uint16,copy=False);return pixels,meta

def contrast(pixels):
    if pixels.dtype!=np.uint16 or pixels.ndim!=2 or not pixels.size:raise ValueError('Nonempty uint16 grayscale required')
    n=pixels.size;low_rank=(n-1)//100;high_rank=((n-1)*99+99)//100;values=np.partition(pixels.ravel(),[low_rank,high_rank]);low=int(values[low_rank]);high=int(values[high_rank])
    if high<=low:raise ValueError('Fixed contrast interval is flat; no fallback')
    bounded=np.clip(pixels,low,high).astype(np.uint32);result=((bounded-low)*255//(high-low)).astype(np.uint8);return result,dict(low_rank=low_rank,high_rank=high_rank,low_value=low,high_value=high,policy='FIXED_1_PERCENT_FLOOR_99_PERCENT_CEIL_INTEGER_RANKS_CLIP_LINEAR_FLOOR_GEOMETRY_ONLY')

def working(pixels,maximum=1536):
    view,tone=contrast(pixels);size=working_size([pixels.shape[1],pixels.shape[0]],maximum);im=Image.fromarray(view);result=np.asarray(im.resize(size,Image.Resampling.LANCZOS) if im.size!=size else im).copy();return result,tone
