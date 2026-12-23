"""Strict JPEG admission and fixed previews; no source normalization."""
import hashlib
from PIL import Image
def prepare(path,expected_dimensions,preview_box=(1800,1800)):
    with Image.open(path) as image:
        frames=getattr(image,'n_frames',1)
        metadata=dict(format=image.format,width=image.width,height=image.height,mode=image.mode,frames=frames,animated=getattr(image,'is_animated',False),orientation=image.getexif().get(274))
        metadata['admitted']=(image.format=='JPEG' and image.mode=='RGB' and frames==1 and not metadata['animated'] and image.size==tuple(expected_dimensions) and metadata['orientation'] in [None,1])
        if not metadata['admitted']:return metadata,[]
        image.load();metadata['decoded_sha256']=hashlib.sha256(image.tobytes()).hexdigest();w,h=image.size;previews=[]
        for kind,rect in [('WHOLE',[0,0,w,h]),('CENTER',[w//5,h//5,4*w//5,4*h//5])]:
            view=image.crop(rect);view.thumbnail(tuple(preview_box),Image.Resampling.LANCZOS);previews.append(dict(kind=kind,rectangle=rect,image=view))
        return metadata,previews
