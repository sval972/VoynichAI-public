from pathlib import Path
import sys,copy,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1085_io as io
from tools.E1085_driver import run,inventory
root=io.BASE+'/qualification/container_v1';io.local(root).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);fixtures=io.read('data/metadata/E1085_owned_PDF_fixtures.json')['records'];checks=0
def check(v):
    global checks
    assert v;checks+=1
good_names=['one','three','rotated','maximum','negative_rotation'];audits={}
for record in fixtures:
    name=record['name'];folder=root+'/'+name;io.local(folder).mkdir();config=folder+'/config.json';io.write(config,dict(source=record['path'],source_bytes=record['bytes'],source_SHA256=record['SHA256']));audit=run(config,folder+'/run',True);audits[name]=audit
    check(audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['all_owned_children_ended']);check(audit['complete_common_contracts_identical']is True)
    if name in good_names:
        n=record['known_owned_page_count'];check(audit['primary']is True and audit['common']==dict(format='PDF',page_count=n,encrypted=False)and audit['page_inventory_counts']==dict(A=n,B=n))
        raw=io.local(record['path']).read_bytes();angles=[int(x)for x in re.findall(rb'/Rotate[ \t\r\n]+(-?[0-9]+)(?![.0-9])',raw)];check(not angles or len(angles)==n)
        for role in ['A','B']:
            value=io.read(folder+'/run/'+role+'_ledger.json');private=value['private'];check(inventory(private,value['common'],role,s));check(len(private['pages'])==n)
            expected=[]
            for i in range(n):
                row=dict(physical_PDF_page=i+1,media_box_as_returned=[0.0,0.0,float(record['dimensions'][0]),float(record['dimensions'][1])],rotation_as_returned=(angles[i]if angles else None)if role=='A'else((angles[i]if angles else 0)%360))
                if role=='A':row['rotation_present_in_parsed_page']=bool(angles)
                else:row['rotation_presence']='NOT_VERIFIED_HIGH_LEVEL_EFFECTIVE_VALUE'
                expected.append(row)
            check(private['pages']==expected)
    else:check(audit['primary']is None and audit['common']is None)
oracle=dict(format='PDF',page_count=3,encrypted=False);io.write(root+'/whole_common_hand_oracle.json',oracle);check(audits['three']['common']==oracle)
source_record=next(v for v in fixtures if v['name']=='three');fault_names=['failure','missing','deadline','disagreement','valid_count_disagreement','private_inventory_mutation','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']
for role in ['A','B']:
    for fault in fault_names:
        folder=root+'/fault_'+role+'_'+fault;io.local(folder).mkdir();source=folder+'/owned.bin';io.local(source).open('xb').write(io.local(source_record['path']).read_bytes());config=folder+'/config.json';io.write(config,dict(source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source),faults={role:fault}));audit=run(config,folder+'/run',True);check(audit['all_owned_children_ended'])
        if fault=='valid_count_disagreement':check(audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['status']=='PDF_CONTAINER_CONTRACT_DISAGREEMENT'and audit['primary']is None)
        else:check(audit['P0']!='PASS_SCOPED_PROVENANCE')
for role in ['A','B']:
    value=io.read(root+'/three/run/'+role+'_ledger.json');base=value['private'];common=value['common'];mutations=[]
    for key,v in [('physical_PDF_page',True),('physical_PDF_page',999),('media_box_as_returned',[0,0,0,1]),('media_box_as_returned',[0,False,72,100]),('rotation_as_returned',True),('rotation_as_returned',90.5)]:
        bad=copy.deepcopy(base);bad['pages'][0][key]=v;mutations.append(bad)
    bad=copy.deepcopy(base);bad['pages']=bad['pages'][:-1];mutations.append(bad)
    bad=copy.deepcopy(base);bad['pages'].reverse();mutations.append(bad)
    for bad in mutations:
        try:inventory(bad,common,role,s);accepted=True
        except Exception:accepted=False
        check(not accepted)
    for key,v in [('page_count',True),('encrypted',0),('format','OTHER')]:
        bad=dict(common,**{key:v})
        try:inventory(base,bad,role,s);accepted=True
        except Exception:accepted=False
        check(not accepted)
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1085*')if p.is_file()and p.suffix=='.py']+[io.SPEC,'data/metadata/E1085_owned_PDF_fixtures.json',root+'/whole_common_hand_oracle.json']
io.write('data/metadata/E1085_container_qualification_v1.json',dict(utc=io.now(),status='PASS',checks=checks,owned_real_PDF_cases=len(fixtures),both_worker_faults=2*len(fault_names),whole_common_hand_oracle=True,complete_known_geometry_rotation_inventories=True,geometry_cross_engine_equality_not_assumed=True,new_source_GETs=0,actual_document_parses=0,actual_document_text_or_images=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1085 real owned PDF containers/full-inventory geometry-rotation/oracle/both-worker process/private-ledger controls PASS; zero actual source GETs or parses.')
