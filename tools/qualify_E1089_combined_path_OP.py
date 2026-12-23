"""Owned end-to-end record links, fake UI receipts; never source or human truth."""
from pathlib import Path
import sys,copy,hashlib,subprocess,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
from tools.E1089_qualification_helpers import *
from tools.E1089_pair_links import validate,save_final
from tools.E1089_render import raster_profile
from tools.E1089_delivery_A import inspect as DA
from tools.E1089_delivery_B import inspect as DB
from tools.E1089_lifecycle import render_summary
assert io.verify(io.OWNED_MANIFEST);root=io.BASE+'/qualification/combined_controls_v1';io.owned(root).mkdir(exist_ok=False);checks=0
def check(v):
    global checks
    assert v;checks+=1
for name in ['Node_pair_adapter','actual_V8_pair_adapter']:
    m=io.read(io.BASE+'/qualification/'+name+'.json');check(m['status']=='PASS'and m['checks']==46 and m['bad_first_zero_emission_cases']==m['bad_second_zero_emission_cases']==18 and m['fake_emitter_only']is True)
io.guard('OP_E1089_Node_pair_qualification_v1');check(io.read(io.BASE+'/qualification/Node_terminal.json')['child_ended'])
source=I['PDFs']['E1088_two']['SHA256'];rasters=[];deliveries={};entries=[]
for i,role in enumerate(S['roles']):
    path=root+'/'+role+'.png';io.owned(path).open('xb').write(io.owned(I['synthetic_PNG']['path']).read_bytes());row=raster_profile(io.owned(path),S);row.update(renderer=role,source_SHA256=source);rasters.append(row)
    item={k:row[k]for k in ['path','bytes','SHA256','dimensions']};envelope,target=capture(item,role);raw=encoded(envelope);capturepath=root+'/'+role+'_capture.json';io.owned(capturepath).open('xb').write(raw)
    a=flow(root+'/flows',i,'DELIVERY',body=raw,target=target);check(a['primary']is True and a['projection']==DA(raw,target,S)==DB(raw,target,S));deliveries[role]=a;m=a['projection']
    entries.append(dict(role=role,expected=item,call_path=target['call_path'],capture=capturepath,capture_SHA256=io.sha(capturepath),encoded_ASCII_SHA256=m['encoded_ASCII_SHA256'],original_prefix=m['original_prefix'],presentation_prefix='data:image/png;base64,',detail='original'))
observation_path=root+'/observation.json';io.owned(observation_path).open('xb').write(io.owned(I['synthetic_observation']).read_bytes());targets=[dict(role=r,dimensions=[600,160])for r in S['roles']];o=flow(root+'/flows',2,'OBSERVATION',body=io.owned(observation_path).read_bytes(),targets=targets);check(o['primary']is True)
raster=dict(P0='PASS_SCOPED_PROVENANCE',primary=True,source_identity_after=True,all_owned_children_ended=True,projection=rasters)
pair=dict(once_each_in_order=True,source_image_calls=2,targets=entries);pairpath=root+'/pair_intent.json';io.write(pairpath,pair)
receipt=dict(status='COMPLETE',pixel_emissions=2,observer_count=1,independent_physical_verification=False,pair_emission_once=True,observation_SHA256=io.sha(observation_path),pair_intent_SHA256=io.sha(pairpath))
spec=dict(S,source_SHA256=source)
def linked(r=raster,d=deliveries,p=pair,v=receipt,a=o,path=pairpath):return validate(spec,r,d,p,v,observation_path,a,path)
check(linked());out=root+'/final.json';value=dict(status='OWNED_SYNTHETIC_PASS',source_reading=False,raster=raster,pair=pair,receipt=receipt,observation_audit=o);h=save_final(out,value);check(h==io.sha(out)and io.read(out)==value);check(reject(lambda:save_final(out,value)))
cases=[]
for shape in [[],rasters[:1],rasters+rasters[:1],list(reversed(rasters))]:
    z=copy.deepcopy(raster);z['projection']=shape;cases.append(dict(r=z))
for key,value in [('source_identity_after',1),('all_owned_children_ended',1),('primary',None)]:
    z=copy.deepcopy(raster);z[key]=value;cases.append(dict(r=z))
for role in S['roles']:
    for key,value in [('whole_capture_SHA256','0'*64),('decoded_SHA256','0'*64),('decoded_bytes',True),('encoded_ASCII_SHA256','0'*64),('dimensions',[601,160]),('image_bytes_or_base64_characters_changed',True),('presentation_prefix','data:application/octet-stream;base64,')]:
        z=copy.deepcopy(deliveries);z[role]['projection'][key]=value;cases.append(dict(d=z))
    for key,value in [('source_identity_after',1),('all_owned_children_ended',1),('complete_contracts_identical',False)]:
        z=copy.deepcopy(deliveries);z[role][key]=value;cases.append(dict(d=z))
    for key,value in [('source_SHA256','0'*64),('SHA256','0'*64),('bytes',0),('path',I['large_PNG']['path'])]:
        z=copy.deepcopy(raster);next(t for t in z['projection']if t['renderer']==role)[key]=value;cases.append(dict(r=z))
for key,value in [('pixel_emissions',True),('observer_count',True),('pair_emission_once',False),('observation_SHA256','0'*64),('pair_intent_SHA256','0'*64),('independent_physical_verification',True)]:
    z=copy.deepcopy(receipt);z[key]=value;cases.append(dict(v=z))
for key,value in [('complete_contracts_identical',False),('source_identity_after',1),('all_owned_children_ended',1),('projection',{})]:
    z=copy.deepcopy(o);z[key]=value;cases.append(dict(a=z))
for i,changes in enumerate(cases):
    dest=root+'/rejected_'+str(i)+'.json'
    def attempt():
        linked(**changes);save_final(dest,dict(incorrect=True))
    check(reject(attempt));check(not io.owned(dest).exists())
# Explicit owned first/third-page raster sentinels with independent MuPDF pixels.
# Read-only existing synthetic PDFs, never any other page of the source document.
sentinel_script=root+'/sentinels.py'
io.owned(sentinel_script).open('x',encoding='utf8').write("from pathlib import Path\nimport sys,hashlib,json\nR=Path(__file__).resolve().parents[5];sys.path.insert(0,str(R))\nfrom tools import E1089_io as io\nassert io.verify(io.OWNED_MANIFEST,'bundled')\ns=io.read(io.SPEC);sys.path.insert(0,str(io.local(s['MuPDF_target'])))\nimport pymupdf\np=io.read('data/metadata/E1089_owned_inputs.json')['PDFs']['E1088_three']['path']\nwith pymupdf.open(io.owned(p))as doc:\n hashes=[hashlib.sha256(doc[i].get_pixmap(matrix=pymupdf.Matrix(120/72,120/72),colorspace=pymupdf.csRGB,alpha=False,annots=False).samples).hexdigest()for i in range(3)]\nassert hashes[0]!=hashes[1] and hashes[2]!=hashes[1]\nio.write('"+root+"/sentinel_result.json',dict(status='PASS',page_RGB_SHA256=hashes,owned_only=True))\n")
command=[S['BUNDLED'],'-B','-X','utf8',str(io.owned(sentinel_script))]
with io.owned(root+'/sentinel_stdout.bin').open('xb')as stdout,io.owned(root+'/sentinel_stderr.bin').open('xb')as stderr:
    p=subprocess.Popen(command,cwd=R,env=io.env(),stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));code=p.wait(timeout=30)
io.write(root+'/sentinel_terminal.json',dict(command=command,parent_pid=os.getpid(),child_pid=p.pid,child_ended=p.poll()is not None,returncode=code));check(code==0);check(io.read(root+'/sentinel_result.json')['status']=='PASS')
# Actual summary cap whole-refusal tests use synthetic metadata only.
summary=dict(P0='PASS_SCOPED_PROVENANCE',status='OWNED',primary=True,projection=None,stages=dict(font=True,raster=True,delivery=True,observation=True),source_image_calls=2,human_pixel_emissions=2,observer_count=1,independent_physical_verification=False);check(type(render_summary(summary))is bytes)
bad=copy.deepcopy(summary);bad['projection']={'owned':'A'*8192};check(reject(lambda:render_summary(bad)))
finish('data/metadata/E1089_combined_path_qualification.json',checks,root,dict(link_mutation_cases=len(cases),both_original_byte_links=True,final_exclusive_write_strict_reread=True,Node_and_actual_V8_checks=92,fake_receipts_and_emitter_only=True,not_independent_physical_verification=True))
print('E1089 owned paired links/strict final/refusal/sentinels/Node+actualV8 controls PASS.')
