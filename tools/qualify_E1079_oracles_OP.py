from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1079_io as io
from tools.E1079_projection_A import inspect as A
from tools.E1079_projection_B import inspect as B
io.guard('OP_E1079_qualification_v1');s=io.read(io.SPEC);root=io.BASE+'/qualification/whole_ledger_oracle_v1';io.local(root).mkdir(exist_ok=False);checks=0
for version in [2,3]:
    ctx='https://iiif.io/api/presentation/'+str(version)+'/context.json';lab={'en':['Add MS 10037']}if version==3 else{'@value':'Add MS 10037','@language':'en'};clab={'none':['f.1r']}if version==3 else{'@value':'f.1r','@language':'none'}
    ik,tk=('id','type')if version==3 else('@id','@type');typ='Canvas'if version==3 else'sc:Canvas'
    nodes=[{ik:'https://owned.invalid/c0',tk:typ,'label':clab,'width':100,'height':200},{ik:'https://owned.invalid/c1',tk:typ,'height':300},{ik:'https://owned.invalid/c2',tk:typ,'label':'','width':400,'height':500}]
    obj={'@context':ctx,ik:s['url'],tk:'Manifest'if version==3 else'sc:Manifest','label':lab,'rights':None,'attribution':''}
    if version==3:obj['items']=nodes
    else:obj['sequences']=[{'canvases':nodes}]
    # Entire expected ledger hand-specified independently of either decoder output.
    expected=dict(status='SUPPORTED_MANIFEST_METADATA',primary=True,summary=dict(version=version,raw_context=ctx,raw_root_label=lab,root_label_present=True,raw_root_id=s['url'],root_id_equals_requested=True,shelfmark_marker=True,marker_matches=[dict(path=['en',0]if version==3 else['@value'],span=[0,12],literal='Add MS 10037')],canvas_count=3,dimensions_complete=False,rights_field_presence=dict(rights=True,license=False,attribution=True,requiredStatement=False)),canvases=[dict(index=0,id='https://owned.invalid/c0',label=clab,label_present=True,width=100,width_present=True,height=200,height_present=True),dict(index=1,id='https://owned.invalid/c1',label=None,label_present=False,width=None,width_present=False,height=300,height_present=True),dict(index=2,id='https://owned.invalid/c2',label='',label_present=True,width=400,width_present=True,height=500,height_present=True)])
    raw=json.dumps(obj,ensure_ascii=True,separators=(',',':')).encode('ascii');path=root+'/manifest_'+str(version)+'.bin';io.local(path).open('xb').write(raw)
    io.write(root+'/expected_'+str(version)+'.json',expected);assert A(raw,s)==expected and B(raw,s)==expected;checks+=1
    nodes[2]['width']=401;changed=json.dumps(obj,separators=(',',':')).encode('ascii');left=A(changed,s);right=B(changed,s);assert left==right and left['summary']==expected['summary']and left!=expected and left['canvases'][2]['width']==401;checks+=1
paths=['tools/qualify_E1079_oracles_OP.py','tools/E1079_projection_A.py','tools/E1079_projection_B.py',io.SPEC]+[p.relative_to(R).as_posix()for p in io.local(root).iterdir()if p.is_file()]
io.write('data/metadata/E1079_oracle_qualification.json',dict(utc=io.now(),status='PASS',complete_hand_specified_oracles=2,checks=checks,ledger_only_mutation_detected_with_identical_summary=True,source_requests=0,bindings={p:io.sha(p)for p in paths}))
print('E1079 both complete hand-specified v2/v3ledgers match; ledger-only mutation detected despite unchanged summary; no source request.')
