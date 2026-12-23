"""Namespace already-qualified PNG/manual codecs for prospective2MiB render contract."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
def put(p,t):io.local(p).open('x',encoding='utf8',newline='\n').write(t)
left=io.local('tools/E934_contract.py').read_text();left=left[left.index('def png('):left.index('\ndef project(')];left=left.replace('512*1024','2097152').replace('10000','2048');put('tools/E1089_png_A.py','import hashlib,struct,zlib\n'+left)
right=io.local('tools/E934_reference.py').read_text();right=right[right.index('def base64manual('):right.index('\ndef unique_pairs(')];right=right.replace('524288','2097152').replace('10000','2048');put('tools/E1089_png_B.py','import hashlib\n'+right)
put('tools/E1089_delivery_A.py','''import json,base64,hashlib
from tools.E1089_png_A import png
def inspect(raw,target,s):
    assert type(raw)is bytes and len(raw)<=s['capture_cap']
    def pairs(items):
        d={}
        for k,v in items:assert k not in d;d[k]=v
        return d
    def bad(x):raise ValueError('Nonfinite')
    d=json.loads(raw.decode('utf8'),object_pairs_hook=pairs,parse_constant=bad);assert type(d)is dict and set(d)=={'tool','args','result'}and d['tool']=='view_image'and d['args']==dict(path=target['call_path'],detail='original')
    v=d['result'];assert type(v)is dict and set(v)=={'detail','image_url'}and v['detail']=='original'and type(v['image_url'])is str
    prefixes={'data:application/octet-stream;base64,':'application/octet-stream','data:image/png;base64,':'image/png'};prefix=next((p for p in prefixes if v['image_url'].startswith(p)),None);assert prefix is not None
    encoded=v['image_url'][len(prefix):];assert len(encoded)<=4*((s['PNG_byte_cap']+2)//3);data=base64.b64decode(encoded,validate=True);assert len(data)<=s['PNG_byte_cap']and base64.b64encode(data).decode('ascii')==encoded
    value=png(data);assert value=={k:target[k]for k in ['bytes','SHA256','dimensions']}and value['dimensions'][0]*value['dimensions'][1]<=s['PNG_area_cap']
    return dict(role=target['role'],declared_MIME=prefixes[prefix],returned_detail='original',original_prefix=prefix,presentation_prefix='data:image/png;base64,',encoded_characters=len(encoded),encoded_ASCII_SHA256=hashlib.sha256(encoded.encode('ascii')).hexdigest(),decoded_bytes=len(data),decoded_SHA256=value['SHA256'],dimensions=value['dimensions'],whole_capture_SHA256=hashlib.sha256(raw).hexdigest(),exact_original_PNG_bytes=True,image_bytes_or_base64_characters_changed=False,human_images_not_yet_emitted=True)
''')
put('tools/E1089_delivery_B.py','''import json,hashlib
from tools.E1089_png_B import base64manual,pngscan
def inspect(raw,target,s):
    if type(raw)!=bytes or len(raw)>s['capture_cap']:raise ValueError('Capture bound')
    def unique(items):
        if len(items)!=len(set(k for k,v in items)):raise ValueError('Duplicate')
        return dict(items)
    def bad(x):raise ValueError('Nonfinite')
    obj=json.loads(raw.decode('utf-8'),object_pairs_hook=unique,parse_constant=bad)
    if type(obj)!=dict or sorted(obj)!=['args','result','tool']or obj['tool']!='view_image':raise ValueError('Envelope')
    args=obj['args']
    if type(args)!=dict or set(args)!={'path','detail'}or args['path']!=target['call_path']or args['detail']!='original':raise ValueError('Invocation')
    v=obj['result']
    if type(v)!=dict or set(v)!={'image_url','detail'}or v['detail']!='original'or type(v['image_url'])!=str:raise ValueError('Result')
    url=v['image_url'];colon=url.find(':');semi=url.find(';');comma=url.find(',')
    if colon!=4 or url[:colon]!='data'or semi<colon or comma<semi or url[semi+1:comma]!='base64':raise ValueError('Data URI')
    mime=url[colon+1:semi]
    if mime not in ['application/octet-stream','image/png']:raise ValueError('Named MIME')
    encoded=url[comma+1:]
    if len(encoded)>4*((s['PNG_byte_cap']+2)//3):raise ValueError('Encoded cap')
    data=base64manual(encoded);value=pngscan(data)
    if len(data)>s['PNG_byte_cap']or value!={k:target[k]for k in ['bytes','SHA256','dimensions']}or value['dimensions'][0]*value['dimensions'][1]>s['PNG_area_cap']:raise ValueError('Exact PNG identity')
    return dict(role=target['role'],declared_MIME=mime,returned_detail=v['detail'],original_prefix=url[:comma+1],presentation_prefix='data:image/png;base64,',encoded_characters=len(encoded),encoded_ASCII_SHA256=hashlib.sha256(encoded.encode('ascii')).hexdigest(),decoded_bytes=len(data),decoded_SHA256=value['SHA256'],dimensions=value['dimensions'],whole_capture_SHA256=hashlib.sha256(raw).hexdigest(),exact_original_PNG_bytes=True,image_bytes_or_base64_characters_changed=False,human_images_not_yet_emitted=True)
''')
print('E1089 two finite PNG/canonical base64/complete envelope consumers prepared for registered2MiB profile; no source/call/pixels.')
