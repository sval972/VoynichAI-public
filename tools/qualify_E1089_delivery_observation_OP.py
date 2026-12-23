from pathlib import Path
import sys,copy,hashlib,base64,struct,zlib,concurrent.futures
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
from tools.E1089_qualification_helpers import *
from tools.E1089_delivery_A import inspect as DA
from tools.E1089_delivery_B import inspect as DB
from tools.E1089_observation_A import inspect as OA
from tools.E1089_observation_B import inspect as OB
from tools.E1089_png_A import png
from tools.E1089_png_B import pngscan,base64manual
assert io.verify(io.OWNED_MANIFEST);root=io.BASE+'/qualification/delivery_observation_controls_v1';io.owned(root).mkdir(exist_ok=False);checks=0
def check(v):
    global checks
    assert v;checks+=1
env,target=capture(I['synthetic_PNG']);raw=encoded(env);data=io.owned(I['synthetic_PNG']['path']).read_bytes();text=base64.b64encode(data).decode('ascii');prefix='data:application/octet-stream;base64,'
oracle=dict(role='POPPLER',declared_MIME='application/octet-stream',returned_detail='original',original_prefix=prefix,presentation_prefix='data:image/png;base64,',encoded_characters=len(text),encoded_ASCII_SHA256=hashlib.sha256(text.encode('ascii')).hexdigest(),decoded_bytes=len(data),decoded_SHA256=I['synthetic_PNG']['SHA256'],dimensions=[600,160],whole_capture_SHA256=hashlib.sha256(raw).hexdigest(),exact_original_PNG_bytes=True,image_bytes_or_base64_characters_changed=False,human_images_not_yet_emitted=True)
for fn in [DA,DB]:check(fn(raw,target,S)==oracle)
io.write(root+'/whole_hand_delivery_oracle.json',oracle)
for item in [I['synthetic_PNG'],I['large_PNG']]:
    for mime in ['image/png','application/octet-stream']:
        e,t=capture(item,mime=mime);r=encoded(e);check(DA(r,t,S)==DB(r,t,S));check(DA(r,t,S)['decoded_bytes']==item['bytes'])
bad=[]
for mutate in [lambda e:e.update(extra=True),lambda e:e.update(tool='other'),lambda e:e['args'].update(detail='high'),lambda e:e['args'].update(path='other'),lambda e:e['result'].update(extra=True),lambda e:e['result'].update(detail='high'),lambda e:e['result'].update(image_url=1),lambda e:e['result'].update(image_url='data:image/jpeg;base64,'+text),lambda e:e['result'].update(image_url=prefix+text+'\n'),lambda e:e['result'].update(image_url=prefix+text[:-1]),lambda e:e['result'].update(image_url=prefix+'%%%%')]:
    e=copy.deepcopy(env);mutate(e);bad.append(encoded(e))
bad += [b'{"tool":"view_image","tool":"view_image"}',b'{"x":NaN}',raw[:-1],b'\xff',b' '* (S['capture_cap']+1)]
for b in bad:
    for fn in [DA,DB]:check(reject(lambda:fn(b,target,S)))
for key,value in [('bytes',True),('bytes',target['bytes']+1),('bytes',S['PNG_byte_cap']+1),('SHA256','0'*64),('dimensions',[601,160]),('dimensions',[True,160]),('role','OTHER'),('call_path','wrong')]:
    t=copy.deepcopy(target);t[key]=value
    for fn in [DA,DB]:check(reject(lambda:fn(raw,t,S)))
def chunk(name,body):return struct.pack('>I',len(body))+name+body+struct.pack('>I',zlib.crc32(name+body)&0xffffffff)
ihdr=data[8:33];iend=data[-12:];idat=data[33:-12]
mutants=[data[:-1],data+b'X',data[:30]+bytes([data[30]^1])+data[31:],data[:8]+ihdr+ihdr+data[33:],data[:8]+data[33:],data[:8]+ihdr+idat+chunk(b'ABCD',b'')+iend,data[:8]+ihdr+idat+chunk(b'abcd',b'')+iend,data[:8]+ihdr+idat+chunk(b'tRNS',b'')+iend,data[:8]+ihdr+idat+chunk(b'acTL',b'12345678')+iend,data[:8]+ihdr+idat+chunk(b'fcTL',b'')+iend,data[:8]+ihdr+idat+chunk(b'fdAT',b'')+iend,io.owned(I['large_PNG']['path']).read_bytes()+b'X']
for width,height,depth,color,interlace in [(0,160,8,2,0),(2049,160,8,2,0),(600,160,16,2,0),(600,160,8,6,0),(600,160,8,2,1)]:mutants.append(data[:8]+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,depth,color,0,0,interlace))+data[33:])
for b in mutants:
    for fn in [png,pngscan]:check(reject(lambda:fn(b)))
for b in [b'',b'a',b'ab',b'abc',b'abcd',bytes(range(256)),data]:check(base64manual(base64.b64encode(b).decode('ascii'))==b)
for b in ['A===','AB==','AAF=','AAA','!!!!','AA==AAAA','AA==\n']:check(reject(lambda:base64manual(b)))
observation=io.read(I['synthetic_observation']);targets=[dict(role=r,dimensions=[600,160])for r in S['roles']];oraw=encoded(observation);expected=dict(primary=True,status='CANDIDATE_GRAPHIC_LABEL_ASSOCIATIONS',observation=observation,all_twelve_candidate_passes=[True]*12,independent_physical_verification=False,actual_pen_contact_ground_truth=False,complete_encoder_established=False,native_Voynich_inference=False)
for fn in [OA,OB]:check(fn(oraw,S,targets)==expected)
io.write(root+'/whole_hand_observation_oracle.json',expected)
for roleindex in [0,1]:
    for key in ['localisation_confidence','label_confidence','association_confidence']:
        z=copy.deepcopy(observation);z['frames'][roleindex]['pairs'][0][key]='MEDIUM';a=OA(encoded(z),S,targets);check(a==OB(encoded(z),S,targets)and a['primary']is None)
    z=copy.deepcopy(observation);z['frames'][roleindex]['first_example_row_unambiguous']=False;z['frames'][roleindex]['row_box']=None
    for pair in z['frames'][roleindex]['pairs']:
        for k in ['glyph_box','label_box','group_box']:pair[k]=None
        for k in ['localisation_confidence','association_confidence']:pair[k]='UNKNOWN'
    a=OA(encoded(z),S,targets);check(a==OB(encoded(z),S,targets)and a['primary']is None)
for key in ['corresponding_groups_visually_compatible']:
    for value in [False,None]:
        z=copy.deepcopy(observation);z[key]=value;check(OA(encoded(z),S,targets)==OB(encoded(z),S,targets)and OA(encoded(z),S,targets)['primary']is None)
mutations=[lambda z:z.update(observer_count=True),lambda z:z.update(native_Voynich_inference=True),lambda z:z.update(complete_encoder_established=True),lambda z:z.update(independent_physical_verification=True),lambda z:z.update(actual_pen_contact_ground_truth=True),lambda z:z.update(corresponding_groups_visually_compatible=1),lambda z:z['frames'][0].update(whole_frame_visible=1),lambda z:z['frames'][0]['pairs'][0].update(order=True),lambda z:z['frames'][0]['pairs'][0].update(expected_label='GUESS'),lambda z:z['frames'][0]['pairs'][0].update(glyph_box=[True,25,65,65]),lambda z:z['frames'][0]['pairs'][0].update(group_box=[-1,0,95,110]),lambda z:z['frames'][0]['pairs'][0].update(glyph_box=[0,0,600,160]),lambda z:z['frames'][0]['pairs'][1].update(group_box=[10,20,190,110]),lambda z:z['frames'][0]['pairs'][0].update(observed_literal='\ud800'),lambda z:z['frames'][0]['pairs'][0].update(observed_literal=None),lambda z:z['frames'][0].update(first_example_row_unambiguous=False)]
for mutation in mutations:
    z=copy.deepcopy(observation);mutation(z)
    for fn in [OA,OB]:check(reject(lambda:fn(encoded(z),S,targets)))
for r in [oraw[:-1],b'{"observer_count":1,"observer_count":1}',b'{"x":Infinity}',b' '*(S['observation_body_cap']+1)]:
    for fn in [OA,OB]:check(reject(lambda:fn(r,S,targets)))
# Fresh actors consume whole synthetic records through the same production gates.
jobs=[('DELIVERY',None),('OBSERVATION',None)]
for mode in ['DELIVERY','OBSERVATION']:
    for role in ['A','B']:
        for fault in ['failure','missing','deadline','ledger_missing','ledger_mutation','ledger_truncation','input_mutation','disagreement','wrong_runtime_context','runtime_hash_mutation','renderer_hash_mutation']:jobs.append((mode,{role:fault}))
def task(pair):
    i,(mode,faults)=pair;return i,flow(root+'/flows',i,mode,faults=faults,body=raw if mode=='DELIVERY'else oraw,target=target if mode=='DELIVERY'else None,targets=targets if mode=='OBSERVATION'else None)
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:results=dict(pool.map(task,enumerate(jobs)))
for i,(mode,faults)in enumerate(jobs):
    a=results[i];check(a['all_owned_children_ended'])
    if faults:
        role,fault=next(iter(faults.items()));check(a['primary']is None)
        if fault in ['wrong_runtime_context','runtime_hash_mutation','renderer_hash_mutation']:
            v=io.read(next(t['result']for t in a['actors']if t['role']==role));check(v['runtime_gate_pass']is False and v['callback_entries']==0)
        elif fault!='disagreement':check(a['P0']!='PASS_SCOPED_PROVENANCE')
    else:check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['primary']is True and a['projection']==(oracle if mode=='DELIVERY'else expected))
finish('data/metadata/E1089_delivery_observation_qualification.json',checks,root,dict(real_production_flows=len(jobs),whole_hand_oracles=True,PNG_exact_2MiB_boundary=True,source_pixels_or_tool_calls=0))
print('E1089 owned delivery/PNG/base64/whole-observation/process controls PASS.')
