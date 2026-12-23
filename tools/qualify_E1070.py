from pathlib import Path
import sys,json,copy,itertools,io as bytesio,base64,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from PIL import Image
from tools import E1070_io as io
from tools.E1070_projection_A import inspect as A
from tools.E1070_projection_B import inspect as B
from tools.E1070_view import validate
from tools.E1070_driver import run
root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);checks=0;fixtures=0
def check(v):
    global checks
    assert v;checks+=1
def sample():
    return dict(whole_frame_visible=True,appearance='HANDWRITTEN',main_column_count=2,paired_rows_visible=True,row_selection_unambiguous=True,selection_note='Owned fixed first/next row',rows=[dict(name=name,word_literal='OWNED_'+str(i),alternatives=[],word_confidence='HIGH',sign_localisation_confidence='HIGH',pairing_confidence='HIGH',visual_note='Owned row')for i,name in enumerate(s['fixed_row_names'])],observer_count=1,independent_paleographic_verification=False)
def test(obj,primary=True,bad=False):
    global fixtures
    raw=obj if type(obj)is bytes else json.dumps(obj,ensure_ascii=True,separators=(',',':')).encode('ascii');values=[]
    for fn in [A,B]:
        try:v=fn(raw,s)
        except Exception:v='REFUSED'
        values.append(v)
    check(values[0]==values[1]);check((values[0]=='REFUSED')==bad)
    if not bad:check(values[0]['primary']is primary and values[0]['complete_record']==obj)
    path=root+'/fixture_'+str(fixtures)+'.bin';fixtures+=1;io.local(path).open('xb').write(raw);return values[0]
base=sample();p=test(base);check(p['summary']['fixed_row_candidate_passes']==[True,True])
for frame,paired,selection in itertools.product([True,False,None],repeat=3):
    d=sample();d.update(whole_frame_visible=frame,paired_rows_visible=paired,row_selection_unambiguous=selection);test(d,True if frame is True and paired is True and selection is True else None)
for role in range(2):
    for key in ['word_confidence','sign_localisation_confidence','pairing_confidence']:
        for value in ['UNKNOWN','LOW','MEDIUM']:
            d=sample();d['rows'][role][key]=value;test(d,False)
    d=sample();d['rows'][role]['word_literal']=None;d['rows'][role]['word_confidence']='UNKNOWN';d['rows'][role]['alternatives']=['OWNED uncertain','OTHER'];test(d,False)
for key,value in [('observer_count',True),('observer_count',2),('independent_paleographic_verification',True),('main_column_count',True),('main_column_count',0),('main_column_count',9),('appearance','LATIN'),('whole_frame_visible',1),('selection_note','x'*513),('translation','UNSUPPORTED')]:
    d=sample();d[key]=value;test(d,bad=True)
for key,value in [('name','OTHER'),('word_literal',''),('word_literal',None),('alternatives',['a']*2),('alternatives',['a']*5),('alternatives',[None]),('word_confidence','CERTAIN'),('visual_note','x'*513),('meaning','UNSUPPORTED')]:
    d=sample();d['rows'][0][key]=value;test(d,bad=True)
d=sample();d['rows'].reverse();test(d,bad=True)
for raw in [b'{}',b'\xff',b'{"x":1,"x":2}',json.dumps(sample()).encode()+b'X',json.dumps(sample()).replace('Owned row','\\ud800').encode()]:test(raw,bad=True)
# Source-free exact delivery equivalence controls, no view_image calls.
buf=bytesio.BytesIO();Image.new('RGB',(16,12),(10,90,200)).save(buf,format='JPEG');jpg=buf.getvalue()
with Image.open(bytesio.BytesIO(jpg))as im:
    im.load();rgb=im.convert('RGB');rgbhash=hashlib.sha256(rgb.tobytes()).hexdigest();pngbuf=bytesio.BytesIO();rgb.save(pngbuf,format='PNG');png=pngbuf.getvalue()
owned=dict(s,alias=root+'/owned_source.jpg',dimensions=[16,12],source_SHA256=hashlib.sha256(jpg).hexdigest(),Pillow_RGB24_SHA256=rgbhash)
def capture(data,mime='jpeg'):return dict(tool='view_image',args=dict(path=str(io.local(owned['alias'])),detail='original'),result=dict(detail='original',image_url='data:image/'+mime+';base64,'+base64.b64encode(data).decode('ascii')))
for data,mime in [(jpg,'jpeg'),(png,'png')]:check(validate(capture(data,mime),owned,R)['complete_pixel_data_preserved'])
bad=[capture(jpg+b'X'),capture(png+b'X','jpeg')]
for key,val in [('detail','high'),('path','WRONG')]:
    c=capture(jpg);c['args'][key]=val;bad.append(c)
c=capture(jpg);c['result']['detail']='high';bad.append(c)
c=capture(jpg);c['result']['image_url']+='!';bad.append(c)
buf=bytesio.BytesIO();Image.new('RGB',(17,12)).save(buf,format='PNG');bad.append(capture(buf.getvalue(),'png'))
buf=bytesio.BytesIO();Image.new('RGB',(16,12),'red').save(buf,format='PNG');bad.append(capture(buf.getvalue(),'png'))
for c in bad:
    try:validate(c,owned,R);refused=False
    except Exception:refused=True
    check(refused)
for i,fault in enumerate([None]+[r+':'+f for r in ['A','B']for f in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']]):
    folder=root+'/flow_'+str(i);io.local(folder).mkdir();source=folder+'/observation.bin';io.local(source).open('xb').write(json.dumps(sample()).encode());c=dict(source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source))
    if fault:r,f=fault.split(':');c['faults']={r:f}
    config=folder+'/config.json';io.write(config,c);a=run(config,folder+'/run',True);check(a['all_owned_children_ended'])
    if fault is None:check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['primary']is True)
    elif fault.endswith(':disagreement'):check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['status']=='WITNESS_DISAGREEMENT'and a['primary']is None)
    else:check(a['P0']!='PASS_SCOPED_PROVENANCE')
whole=b'OWNED WHOLE ASCII\n'
for value,want in [(dict(exit_code=0,output=whole.decode()),True),(dict(exit_code=True,output=whole.decode()),False),(dict(exit_code=1,output=whole.decode()),False),(dict(exit_code=0,output=whole.decode()[:-1]),False),(dict(exit_code=0,output=whole.decode(),session_id=1),False)]:
    try:got=io.exact_return(value,whole)
    except Exception:got=False
    check(got is want)
check(len(io.render(dict(P0='OWNED',status='OWNED',primary=True,complete_ledgers_identical=True,projection=p)))<=s['view_cap'])
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1070*')if p.is_file()and p.suffix=='.py']+['tools/E1010_process_tree_v2.py',io.SPEC]
io.write('data/metadata/E1070_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,observation_fixtures=fixtures,actual_source_pixel_views=0,view_image_calls=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1070 owned whole-delivery/uncertainty/record/gate/process/receipt checks PASS;0actual source views.')
