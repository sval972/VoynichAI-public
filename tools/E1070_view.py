"""Whole tool-delivery validation; never emits pixels or substitutes an image."""
import base64,hashlib,io as bytesio
from PIL import Image
def validate(capture,s,root):
    assert type(capture)is dict and set(capture)=={'tool','args','result'}and capture['tool']=='view_image'
    assert capture['args']==dict(path=str(root/s['alias']),detail='original')
    value=capture['result'];assert type(value)is dict and set(value)=={'image_url','detail'}and value['detail']=='original'and type(value['image_url'])is str
    url=value['image_url'];prefix,comma,data=url.partition(',');assert comma and prefix in ['data:image/jpeg;base64','data:image/png;base64'];raw=base64.b64decode(data,validate=True);assert base64.b64encode(raw).decode('ascii')==data and len(raw)<=s['delivery_cap']
    sha=hashlib.sha256(raw).hexdigest()
    if prefix=='data:image/jpeg;base64':assert sha==s['source_SHA256'];kind='BYTE_IDENTICAL_JPEG'
    else:
        with Image.open(bytesio.BytesIO(raw))as im:
            assert im.format=='PNG'and list(im.size)==s['dimensions'];im.load();assert hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()==s['Pillow_RGB24_SHA256']
        kind='LOSSLESS_PNG_RGB24_EQUIVALENT'
    return dict(status='MECHANICALLY_VALIDATED_BEFORE_PIXEL_EMISSION',delivery_profile=kind,delivery_bytes=len(raw),delivery_SHA256=sha,complete_pixel_data_preserved=True,human_pixel_delivery_not_yet_asserted=True)
