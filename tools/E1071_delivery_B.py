"""Separate envelope delimiters and unchanged E934/E935 manual quartet decoder."""
import json,hashlib
from tools.E934_reference import base64manual
def inspect(raw,s):
    if type(raw)!=bytes or len(raw)>s['capture_cap']:raise ValueError('Capture bound')
    def unique(items):
        if len(items)!=len(set(k for k,v in items)):raise ValueError('Duplicate')
        return dict(items)
    def nonfinite(x):raise ValueError('Constant')
    obj=json.loads(raw.decode('utf-8'),object_pairs_hook=unique,parse_constant=nonfinite)
    if type(obj)!=dict or sorted(obj)!=['args','result','tool']or obj['tool']!='view_image':raise ValueError('Envelope')
    args=obj['args']
    if type(args)!=dict or set(args)!=set(['path','detail'])or args['path']!=s['original_call_path']or args['detail']!='original':raise ValueError('Original invocation')
    value=obj['result']
    if type(value)!=dict or set(value)!=set(['image_url','detail'])or value['detail']!='original'or type(value['image_url'])!=str:raise ValueError('Result')
    url=value['image_url'];colon=url.find(':');semi=url.find(';');comma=url.find(',')
    if colon!=4 or url[:colon]!='data'or semi<colon or comma<semi or url[semi+1:comma]!='base64':raise ValueError('Data URI grammar')
    mime=url[colon+1:semi]
    if mime not in ['application/octet-stream','image/jpeg']:raise ValueError('Named MIME')
    encoded=url[comma+1:]
    if len(encoded)>4*((s['decoded_cap']+2)//3):raise ValueError('Encoded cap')
    data=base64manual(encoded)
    if len(data)>s['decoded_cap']or len(data)!=s['original_image_bytes']or hashlib.sha256(data).hexdigest()!=s['original_image_SHA256']:raise ValueError('Exact original JPEG identity')
    summary=dict(declared_MIME=mime,returned_detail=value['detail'],original_prefix=url[:comma+1],presentation_prefix='data:image/jpeg;base64,',encoded_characters=len(encoded),encoded_ASCII_SHA256=hashlib.sha256(encoded.encode('ascii')).hexdigest(),decoded_bytes=len(data),decoded_SHA256=hashlib.sha256(data).hexdigest(),whole_capture_SHA256=hashlib.sha256(raw).hexdigest(),exact_original_JPEG_bytes=True,image_bytes_or_base64_characters_changed=False,new_view_image_calls=0,human_images_not_yet_emitted=True)
    return dict(status='EXACT_RETAINED_JPEG_READY_FOR_FIRST_EMISSION',primary=True,summary=summary,complete_record=summary)
