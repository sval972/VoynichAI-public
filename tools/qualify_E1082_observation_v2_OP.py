from pathlib import Path
import sys,json,copy,base64,hashlib,io as bytesio
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from PIL import Image
from tools import E1082_io as io
from tools.E1082_projection_A import inspect as A
from tools.E1082_projection_B import inspect as B
from tools.E1082_driver import run
from tools.E1082_combined_path import validate,save_final
root=io.BASE+'/qualification/observation/v2';io.local(root).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);checks=0;fixtures=0
def check(v):
    global checks
    assert v;checks+=1
def encode(v):return json.dumps(v,ensure_ascii=True,separators=(',',':')).encode('ascii')
def record():
    leaves=[]
    for role in ['ENGLISH','CHARACTERY']:
        groups=[]
        for i,name in enumerate(['FIRST_GROUP','NEXT_GROUP']):
            group=dict(name=name,box=[10+30*i,20,30+30*i,40],localisation_confidence='HIGH',visual_note='OWNED candidate group')
            if role=='ENGLISH':group.update(literal=['Alpha','Beta'][i],alternatives=[],reading_confidence='HIGH')
            groups.append(group)
        leaves.append(dict(role=role,whole_frame_visible=True,appearance='HANDWRITTEN',main_leaf_unambiguous=True,first_body_row_unambiguous=True,selection_unambiguous=True,row_box=[0,10,100,50],selection_note='OWNED fixed first body row',groups=groups))
    return dict(leaves=leaves,observer_count=1,independent_paleographic_verification=False,word_correspondence_established=False,complete_encoder_established=False,native_Voynich_inference=False,observations=['OWNED observed groups'],inferences=[],unknowns=['OWNED meanings remain unknown'],contradictions=[])
def test(obj,primary=True,status=None,bad=False):
    global fixtures
    raw=obj if type(obj)is bytes else encode(obj);values=[]
    for fn in [A,B]:
        try:value=fn(raw,s)
        except Exception:value='REFUSED'
        values.append(value)
    check(values[0]==values[1]);check((values[0]=='REFUSED')is bad)
    if not bad:
        check(values[0]['primary']is primary)
        if status:check(values[0]['status']==status)
    io.local(root+'/fixture_'+str(fixtures)+'.bin').open('xb').write(raw);fixtures+=1
    return values[0]
owned=record();expected_summary=dict(observation=copy.deepcopy(owned),fixed_group_candidate_passes=[True,True,True,True],mechanical_record_check='PASS',observer_count=1,independent_paleographic_verification=False,word_correspondence_established=False)
expected=dict(status='FIXED_FIRST_GROUP_CANDIDATES_ONLY',primary=True,summary=expected_summary,complete_record=expected_summary)
check(test(owned)==expected);io.write(root+'/whole_hand_record_oracle.json',expected)
for leaf_i in [0,1]:
    for key in ['whole_frame_visible','main_leaf_unambiguous','first_body_row_unambiguous','selection_unambiguous']:
        obj=record();obj['leaves'][leaf_i][key]=False;test(obj,None,'UNASSESSED_FRAME_OR_FIRST_GROUP_SELECTION')
        obj=record();obj['leaves'][leaf_i][key]=1;test(obj,bad=True)
    obj=record();obj['leaves'][leaf_i]['row_box']=None;test(obj,None)
    for box in [[True,10,100,50],[0,10,0,50],[-1,10,100,50],[0,10,100,1000000],[0,10,100],{},'BOX']:
        obj=record();obj['leaves'][leaf_i]['row_box']=box;test(obj,bad=True)
    for group_i in [0,1]:
        for conf in ['MEDIUM','LOW','UNKNOWN']:
            obj=record();obj['leaves'][leaf_i]['groups'][group_i]['localisation_confidence']=conf;test(obj,False)
        obj=record();obj['leaves'][leaf_i]['groups'][group_i]['box']=None;test(obj,False)
        for key,val in [('box',[0,0,2,2]),('box',[10,20,10,40]),('box',[False,20,30,40]),('localisation_confidence','CERTAIN'),('name','WRONG'),('visual_note','')]:
            obj=record();obj['leaves'][leaf_i]['groups'][group_i][key]=val;test(obj,bad=True)
    obj=record();obj['leaves'][leaf_i]['groups'].reverse();test(obj,bad=True)
    obj=record();obj['leaves'][leaf_i]['groups'][1]['box']=[1,20,5,40];test(obj,bad=True)
for i in [0,1]:
    for key,value in [('literal',None),('reading_confidence','MEDIUM'),('reading_confidence','LOW'),('reading_confidence','UNKNOWN'),('alternatives',['Alternative'])]:
        obj=record();obj['leaves'][0]['groups'][i][key]=value;test(obj,False)
    for key,value in [('literal',''),('literal',' '+chr(9)),('literal',1),('literal','x'*129),('alternatives',['A']*2),('alternatives',['1','2','3','4','5']),('alternatives',[None]),('reading_confidence',True)]:
        obj=record();obj['leaves'][0]['groups'][i][key]=value;test(obj,bad=True)
for flag in ['independent_paleographic_verification','word_correspondence_established','complete_encoder_established','native_Voynich_inference']:
    for value in [True,0,None,'False']:
        obj=record();obj[flag]=value;test(obj,bad=True)
for value in [True,2,None]:obj=record();obj['observer_count']=value;test(obj,bad=True)
obj=record();obj['leaves'].reverse();test(obj,bad=True)
obj=record();obj['leaves'][1]['groups'][0]['literal']='No invented word';test(obj,bad=True)
obj=record();obj['extra']='No extra';test(obj,bad=True)
for key in ['observations','inferences','unknowns','contradictions']:
    obj=record();obj[key]=['x'*301];test(obj,bad=True)
    obj=record();obj[key]=['x']*9;test(obj,bad=True)
obj=record();obj['leaves'][0]['groups'][0]['literal']=chr(0xD800);test(obj,bad=True)
for raw in [b'{}',b'\xff',encode(record())+b'X',encode(record()).replace(b'"observer_count":1',b'"observer_count":1,"observer_count":1')]:test(raw,bad=True)
for fn in [A,B]:
    for key,value in [('body_cap',1),('summary_payload_cap',1)]:
        try:fn(encode(record()),dict(s,**{key:value}));accepted=True
        except Exception:accepted=False
        check(not accepted)
for i,fault in enumerate([None]+[r+':'+f for r in ['A','B']for f in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']]):
    folder=root+'/flow_'+str(i);io.local(folder).mkdir();source=folder+'/record.bin';io.local(source).open('xb').write(encode(record()));c=dict(mode='OBSERVATION',source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source))
    if fault:r,f=fault.split(':');c['faults']={r:f}
    path=folder+'/config.json';io.write(path,c);audit=run(path,folder+'/run',True);check(audit['all_owned_children_ended'])
    if fault is None:check(audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['projection']==expected)
    elif fault.endswith(':disagreement'):check(audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['status']=='WITNESS_DISAGREEMENT'and audit['primary']is None)
    else:check(audit['P0']!='PASS_SCOPED_PROVENANCE')
folder=root+'/combined';io.local(folder).mkdir();buf=bytesio.BytesIO();Image.new('RGB',(16,12),(20,100,180)).save(buf,format='JPEG');image=buf.getvalue();h=hashlib.sha256(image).hexdigest();deliveries={};targets=[];intent_targets=[]
for original in s['targets']:
    buf=bytesio.BytesIO();Image.new('RGB',tuple(original['dimensions']),(20,100,180)).save(buf,format='JPEG');image=buf.getvalue();h=hashlib.sha256(image).hexdigest()
    with Image.open(bytesio.BytesIO(image))as fixture:check(list(fixture.size)==original['dimensions'])
    role=original['role'];target=dict(original,original_image_bytes=len(image),original_image_SHA256=h,original_call_path=str(io.local(folder+'/'+role+'.jpg')));spec=dict(s,**target);targets.append(target)
    envelope=dict(tool='view_image',args=dict(path=target['original_call_path'],detail='original'),result=dict(detail='original',image_url='data:application/octet-stream;base64,'+base64.b64encode(image).decode('ascii')));source=folder+'/'+role+'_capture.bin';io.local(source).open('xb').write(encode(envelope));config=folder+'/'+role+'_config.json';io.write(config,dict(mode='DELIVERY',target_role=role,owned_spec=spec,source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source)));audit=run(config,folder+'/'+role+'_run',True);deliveries[role]=audit;check(audit['primary']is True and audit['complete_ledgers_identical']);m=audit['projection']['summary']
    intent_targets.append(dict(role=role,source_SHA256=h,source_bytes=len(image),capture_SHA256=m['whole_capture_SHA256'],encoded_ASCII_SHA256=m['encoded_ASCII_SHA256'],original_prefix=m['original_prefix'],presentation_prefix=m['presentation_prefix'],detail='original',dimensions=target['dimensions']))
intentpath=folder+'/intent.json';value=dict(owned_fixture=True,targets=intent_targets);io.write(intentpath,value);intent=dict(path=intentpath,value=value)
source=folder+'/observation.json';io.write(source,record());config=folder+'/observation_config.json';io.write(config,dict(mode='OBSERVATION',source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source)));audit=run(config,folder+'/observation_run',True)
receipt=dict(owned_fixture=True,status='COMPLETE',pixel_emissions=2,observer_count=1,independent_paleographic_verification=False,observation_SHA256=io.sha(source),pair_view_intent_SHA256=io.sha(intentpath),pair_emission_once=True);check(validate(dict(s,targets=targets),deliveries,intent,receipt,source,audit))
final=folder+'/final.json';save_final(final,dict(owned_fixture=True,status='PASS',receipt=receipt,projection=audit['projection']));check(io.read(final)['projection']==expected)
for i,field in enumerate(['pixel_emissions','observer_count','observation_SHA256','pair_view_intent_SHA256','pair_emission_once']):
    bad=copy.deepcopy(receipt);bad[field]='WRONG';dest=folder+'/bad_final_'+str(i)+'.json'
    try:validate(dict(s,targets=targets),deliveries,intent,bad,source,audit);save_final(dest,{'OWNED':'must not write'});accepted=True
    except Exception:accepted=False
    check(not accepted and not io.local(dest).exists())
for role in ['ENGLISH','CHARACTERY']:
    config=io.BASE+'/delivery_'+role+'.json';out=io.BASE+'/delivery_run/'+role;c=dict(mode='DELIVERY',target_role=role);check(io.config_paths(c,config,out))
    for wrong in [dict(c,target_role='OTHER'),dict(c,mode='OTHER')]:
        try:io.config_paths(wrong,config,out);accepted=True
        except Exception:accepted=False
        check(not accepted)
check(io.config_paths(dict(mode='OBSERVATION'),io.BASE+'/analysis_config.json',io.BASE+'/run'))
check(len(io.render(dict(P0='OWNED',status=expected['status'],primary=True,complete_ledgers_identical=True,projection=expected)))<=s['view_cap'])
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1082*')if p.is_file()and p.suffix=='.py']+['tools/E1071_delivery_A.py','tools/E1071_delivery_B.py','tools/E934_reference.py',io.SPEC,root+'/whole_hand_record_oracle.json']
io.write('data/metadata/E1082_observation_qualification_v2.json',dict(utc=io.now(),status='PASS',checks=checks,fixtures=fixtures,whole_hand_oracle=True,observation_both_worker_faults=16,full_combined_owned_path=True,combined_refusal_finals_absent=5,actual_source_calls=0,actual_pixels=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1082 complete owned record/gate/geometry/uncertainty/combined receipt-final qualification PASS; zero source calls or pixels.')
