from pathlib import Path
import sys,json,copy,base64,hashlib,io as bytesio
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from PIL import Image
from tools import E1071_io as io
from tools.E1071_delivery_A import inspect as A
from tools.E1071_delivery_B import inspect as B
from tools.E1071_driver import run
root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);checks=0;fixtures=0
def check(v):
    global checks
    assert v;checks+=1
buf=bytesio.BytesIO();Image.new('RGB',(16,12),(1,90,200)).save(buf,format='JPEG');jpeg=buf.getvalue();owned=dict(s,original_image_bytes=len(jpeg),original_image_SHA256=hashlib.sha256(jpeg).hexdigest(),original_call_path=str(io.local(root+'/owned.jpg')))
def envelope(data=jpeg,mime='application/octet-stream',spec=owned):return dict(tool='view_image',args=dict(path=spec['original_call_path'],detail='original'),result=dict(detail='original',image_url='data:'+mime+';base64,'+base64.b64encode(data).decode('ascii')))
def test(value,bad=False,spec=owned):
    global fixtures
    raw=value if type(value)is bytes else json.dumps(value,separators=(',',':')).encode();values=[]
    for fn in [A,B]:
        try:v=fn(raw,spec)
        except Exception:v='REFUSED'
        values.append(v)
    check(values[0]==values[1]);check((values[0]=='REFUSED')==bad)
    if not bad:
        check(values[0]['primary']is True);check(values[0]['summary']['decoded_SHA256']==spec['original_image_SHA256']);check(values[0]['summary']['decoded_bytes']==spec['original_image_bytes']);check(values[0]['summary']['whole_capture_SHA256']==hashlib.sha256(raw).hexdigest())
    path=root+'/fixture_'+str(fixtures)+'.bin';fixtures+=1;io.local(path).open('xb').write(raw);return values[0]
for mime in ['application/octet-stream','image/jpeg']:test(envelope(mime=mime))
for mime in ['image/png','text/plain','application/octet-stream;other=1','IMAGE/JPEG']:test(envelope(mime=mime),True)
for size in [1,2,3,4,5,6,7,8,15,16,17,524288]:
    data=bytes((i%251 for i in range(size)));spec=dict(owned,original_image_bytes=size,original_image_SHA256=hashlib.sha256(data).hexdigest());test(envelope(data,spec=spec),spec=spec)
test(envelope(jpeg+b'X'),True);test(envelope(jpeg[:-1]),True)
for change in ['extra','path','detail','result_detail','space','badpad','invalidchar','source_type']:
    d=envelope()
    if change=='extra':d['extra']=True
    elif change=='path':d['args']['path']='WRONG'
    elif change=='detail':d['args']['detail']='high'
    elif change=='result_detail':d['result']['detail']='high'
    elif change=='space':d['result']['image_url']+='\n'
    elif change=='badpad':d['result']['image_url']='data:application/octet-stream;base64,AB=='
    elif change=='invalidchar':d['result']['image_url']+='!'
    else:d['result']['image_url']=None
    test(d,True)
over=b'x'*524289;test(envelope(over),True)
for raw in [b'{}',b'\xff',b'{"x":1,"x":2}',json.dumps(envelope()).encode()+b'X']:test(raw,True)
for i,fault in enumerate([None]+[r+':'+f for r in ['A','B']for f in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']]):
    folder=root+'/delivery_flow_'+str(i);io.local(folder).mkdir();source=folder+'/capture.bin';io.local(source).open('xb').write(json.dumps(envelope()).encode());c=dict(mode='DELIVERY',owned_spec=owned,source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source))
    if fault:r,f=fault.split(':');c['faults']={r:f}
    config=folder+'/config.json';io.write(config,c);a=run(config,folder+'/run',True);check(a['all_owned_children_ended'])
    if fault is None:check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['primary']is True)
    elif fault.endswith(':disagreement'):check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['status']=='WITNESS_DISAGREEMENT'and a['primary']is None)
    else:check(a['P0']!='PASS_SCOPED_PROVENANCE')
record=dict(whole_frame_visible=True,appearance='HANDWRITTEN',main_column_count=2,paired_rows_visible=True,row_selection_unambiguous=True,selection_note='OWNED fixed rows',rows=[dict(name=name,word_literal=None,alternatives=[],word_confidence='UNKNOWN',sign_localisation_confidence='LOW',pairing_confidence='MEDIUM',visual_note='OWNED unread row')for name in s['fixed_row_names']],observer_count=1,independent_paleographic_verification=False)
folder=root+'/observation_flow';io.local(folder).mkdir();source=folder+'/observation.bin';io.local(source).open('xb').write(json.dumps(record).encode());config=folder+'/config.json';io.write(config,dict(mode='OBSERVATION',source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source)));a=run(config,folder+'/run',True);check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['primary']is False and a['complete_ledgers_identical'])
for raw,want in [(b'OWNED\n',True),(b'OWNED',False)]:
    try:got=io.exact_return(dict(exit_code=0,output=raw.decode()),b'OWNED\n')
    except Exception:got=False
    check(got is want)
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1071*')if p.is_file()and p.suffix=='.py']+['tools/E934_reference.py','tools/E1070_projection_A.py','tools/E1070_projection_B.py','data/metadata/E1070_qualification.json','tools/E1010_process_tree_v2.py',io.SPEC]
io.write('data/metadata/E1071_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,delivery_fixtures=fixtures,fresh_observation_flow=True,unchanged_observation_qualification_reused=True,actual_retained_payload_decodes=0,actual_human_image_emissions=0,new_view_image_calls=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1071 owned whole-envelope/exact-byte/manual-base64/fresh-mode/record/process qualification PASS;0actual payload decodes or images.')
