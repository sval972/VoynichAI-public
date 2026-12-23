from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as old
from tools.E1089_companion_delivery_auth_v1 import capture_contract
from tools.E1091_qualification_helpers import reject
checks=0;s=old.read(old.SPEC);roles=['POPPLER','MUPDF'];rows=[dict(renderer=role,path=old.BASE+'/rasters/'+role+'.png',bytes=7,SHA256='a'*64,dimensions=[10,10],source_SHA256=s['source_SHA256'])for role in roles];r=dict(P0='PASS_SCOPED_PROVENANCE',primary=True,source_identity_after=True,all_owned_children_ended=True,projection=rows)
def check(v):
    global checks
    assert v;checks+=1
for role,row in zip(roles,rows):
    target=dict(role=role,path=row['path'],call_path=str(old.local(row['path'])),bytes=7,SHA256='a'*64,dimensions=[10,10]);item=dict(tool='view_image',args=dict(path=target['call_path'],detail='original'),capture=old.BASE+'/captures/'+role+'.json',target=target);check(capture_contract(item,r,role,s))
    for field,value in [('path','data/raw/UNAUTHORIZED_OWNED_PLACEHOLDER.png'),('call_path','wrong'),('bytes',True),('SHA256','0'*64),('dimensions',[True,10]),('dimensions',[11,10]),('role','OTHER')]:
        z=copy.deepcopy(item);z['target'][field]=value;check(reject(lambda:capture_contract(z,r,role,s)))
    for field,value in [('primary',1),('source_identity_after',1),('all_owned_children_ended',1),('projection',rows[:1])]:
        z=copy.deepcopy(r);z[field]=value;check(reject(lambda:capture_contract(item,z,role,s)))
    z=copy.deepcopy(r);z['projection'][roles.index(role)]['source_SHA256']='0'*64;check(reject(lambda:capture_contract(item,z,role,s)))
    z=copy.deepcopy(item);z['capture']='elsewhere.json';check(reject(lambda:capture_contract(z,r,role,s)))
    z=copy.deepcopy(item);z['args']['detail']='high';check(reject(lambda:capture_contract(z,r,role,s)))
paths=['tools/E1089_companion_delivery_auth_v1.py','tools/qualify_E1089_capture_authorization_OP.py'];old.write('data/metadata/E1089_capture_authorization_qualification_v1.json',dict(utc=old.now(),status='PASS',checks=checks,owned_metadata_only=True,image_tool_calls=0,pixel_emissions=0,unauthorized_or_changed_source_paths_refused=True,bindings={p:old.sha(p)for p in paths}));print('E1089 capture authorization fixed-role/source/PNG-identity/type metadata checks PASS; zero image calls.')
