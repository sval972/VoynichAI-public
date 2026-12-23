"""Complete original envelope plus strict standard base64; exact retained JPEG only."""
import json,base64,hashlib
def inspect(raw,s):
    assert type(raw)is bytes and len(raw)<=s['capture_cap']
    def pairs(items):
        d={}
        for k,v in items:assert k not in d;d[k]=v
        return d
    def no_constant(x):raise ValueError('Nonfinite')
    d=json.loads(raw.decode('utf8'),object_pairs_hook=pairs,parse_constant=no_constant)
    assert type(d)is dict and set(d)=={'tool','args','result'}and d['tool']=='view_image'and d['args']==dict(path=s['original_call_path'],detail='original')
    v=d['result'];assert type(v)is dict and set(v)=={'detail','image_url'}and v['detail']=='original'and type(v['image_url'])is str
    prefixes={'data:application/octet-stream;base64,':'application/octet-stream','data:image/jpeg;base64,':'image/jpeg'};prefix=next((p for p in prefixes if v['image_url'].startswith(p)),None);assert prefix is not None
    encoded=v['image_url'][len(prefix):];assert len(encoded)<=4*((s['decoded_cap']+2)//3);data=base64.b64decode(encoded,validate=True);assert len(data)<=s['decoded_cap']and base64.b64encode(data).decode('ascii')==encoded
    digest=hashlib.sha256(data).hexdigest();assert len(data)==s['original_image_bytes']and digest==s['original_image_SHA256']
    summary=dict(declared_MIME=prefixes[prefix],returned_detail='original',original_prefix=prefix,presentation_prefix='data:image/jpeg;base64,',encoded_characters=len(encoded),encoded_ASCII_SHA256=hashlib.sha256(encoded.encode('ascii')).hexdigest(),decoded_bytes=len(data),decoded_SHA256=digest,whole_capture_SHA256=hashlib.sha256(raw).hexdigest(),exact_original_JPEG_bytes=True,image_bytes_or_base64_characters_changed=False,new_view_image_calls=0,human_images_not_yet_emitted=True)
    return dict(status='EXACT_RETAINED_JPEG_READY_FOR_FIRST_EMISSION',primary=True,summary=summary,complete_record=summary)
