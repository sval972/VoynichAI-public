from pathlib import Path
import sys,subprocess,concurrent.futures
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
from tools.E1089_qualification_helpers import *
from tools.E1089_driver import font_inventory
from PIL import Image,ImageChops
assert io.verify(io.OWNED_MANIFEST);root=io.BASE+'/qualification/engine_controls_v2';io.owned(root).mkdir(exist_ok=False);checks=0
def check(v):
    global checks
    assert v;checks+=1
with io.owned(root+'/font_stdout.bin').open('xb')as o,io.owned(root+'/font_stderr.bin').open('xb')as e:
    p=subprocess.run([S['BUNDLED'],'-B','-X','utf8',str(R/'tools/qualify_E1089_font_objects_v2_OP.py')],cwd=R,env=io.env(),stdout=o,stderr=e,timeout=30)
check(p.returncode==0);check(io.read(io.BASE+'/qualification/font_object_checks_v2.json')['status']=='PASS')
jobs=[]
for name in ['E1085_three','E1085_rotated','E1088_three','E1088_blank_second']:jobs.append(('RASTER',name,None,None))
for name in I['PDFs']:jobs.append(('FONT',name,None,None))
jobs.append(('FONT','E1088_two',None,3))
for role in ['A','B']:
    for fault in ['failure','missing','deadline','ledger_missing','ledger_mutation','ledger_truncation','input_mutation','private_inventory_mutation','disagreement','wrong_runtime_context','runtime_hash_mutation','renderer_hash_mutation']:jobs.append(('FONT','E1088_two',{role:fault},None))
for role in S['roles']:
    for fault in ['failure','missing','deadline','ledger_missing','input_mutation','wrong_runtime_context','runtime_hash_mutation','renderer_hash_mutation']:jobs.append(('RASTER','E1088_two',{role:fault},None))
def task(pair):
    i,(mode,name,faults,count)=pair;return i,flow(root,i,mode,name,faults,count=count)
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:results=dict(pool.map(task,enumerate(jobs)))
for i,(mode,name,faults,count)in enumerate(jobs):
    a=results[i];check(a['all_owned_children_ended'])
    if faults:
        role,fault=next(iter(faults.items()));check(a['primary']is None)
        if fault in ['wrong_runtime_context','runtime_hash_mutation','renderer_hash_mutation']:
            v=io.read(next(t['result']for t in a['actors']if t['role']==role));check(v['runtime_gate_pass']is False and v['callback_entries']==0)
        elif fault in ['failure','missing','deadline','ledger_missing','ledger_mutation','ledger_truncation','input_mutation','private_inventory_mutation']:check(a['P0']!='PASS_SCOPED_PROVENANCE')
    elif count or name in ['E1085_one','E1088_encrypted','E1088_one_only','E1088_missingEOF','E1088_corrupt']:check(a['primary']is None)
    else:
        check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['primary']is True)
        if mode=='RASTER':
            for row in a['projection']:
                check(row['dimensions']==I['PDFs'][name]['expected_page2_dimensions'])
                with Image.open(io.local(row['path']))as im:
                    if I['PDFs'][name]['known_blank']:check(im.getextrema()==((255,255),)*3)
                    else:
                        bounds=ImageChops.difference(im,Image.new('RGB',im.size,'white')).getbbox();oracle=I['hand_geometry_oracles']['known_text_ink_bounds'];check(bounds is not None and oracle[0]<=bounds[0]<bounds[2]<=oracle[2]and oracle[1]<=bounds[1]<bounds[3]<=oracle[3])
# The smoke's two-page PDF and the three-page PDF have identical selected page2.
smoke=io.read(io.BASE+'/qualification/engine_smoke_v1/2/audit.json');three=results[2]
for l,r in zip(smoke['projection'],three['projection']):check(l['RGB_SHA256']==r['RGB_SHA256'])
# A sentinel control requires text on page2 to differ from the known blank second page.
blank=results[3]
for l,r in zip(smoke['projection'],blank['projection']):check(l['RGB_SHA256']!=r['RGB_SHA256'])
positive=next(a for i,a in results.items()if jobs[i]==('FONT','E1088_two',None,None));v=io.read(positive['actors'][0]['result']);ledger=io.read(v['ledger']['path'])
for key,value in [('font_count',True),('font_count',129),('document_text_API_calls',True)]:
    z=copy.deepcopy(ledger['private']);z[key]=value;check(reject(lambda:font_inventory(z,v['projection'],'A',2,S)))
z=copy.deepcopy(ledger['private']);z['fonts'][0]['index']=2;check(reject(lambda:font_inventory(z,v['projection'],'A',2,S)))
finish('data/metadata/E1089_engine_qualification_v2.json',checks,root,dict(real_production_flows=len(jobs),font_hand_checks=io.read(io.BASE+'/qualification/font_object_checks_v2.json')['checks'],zero_source_font_or_render_calls=True,independent_engines_shared_PNG_decoder=True,first_third_page_sentinel='Original owned multi-page fixtures have distinct unselected-page text; selected-page two/three equivalence plus blank-second inequality verified. No source other-page API.'))
print('E1089 owned production engine/font/process/runtime/geometry controls PASS.')
