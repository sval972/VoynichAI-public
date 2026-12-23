from pathlib import Path
import sys,copy,concurrent.futures,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1091_io as io
from tools.E1091_qualification_helpers import *
from tools.E1091_contract import validate,typed
from tools.E1091_canonical_B import parse,Name,Ref,Opaque
from tools.E1091_owned_fixture_check import check as literal
assert io.verify(MANIFEST);s=io.read(io.SPEC);records=io.read('data/metadata/E1091_owned_inputs_v1.json')['records'];root=io.BASE+'/qualification/full_controls_v1';io.owned(root).mkdir(exist_ok=False);checks=0
def check(v):
    global checks
    assert v;checks+=1
# Independent semantic grammar oracles, including Name versus reference R.
for text,expected in [('<< /Font << /F1 6 0 R >> >>',{'Font':{'F1':Ref(6,0)}}),('[1 -2 3.5 true false null /X]',[1,-2,3.5,True,False,None,Name('X')]),('<< /F#31 7 0 R >>',{'F1':Ref(7,0)}),('<< /S (a\\(b\\)) /H <00ff> >>',{'S':Opaque('(a\\(b\\))'),'H':Opaque('<00ff>')})]:check(parse(text)==expected)
for text in ['<< /X 1 /X 2 >>','<< /F1 5 0 R /F#31 6 0 R >>','<< /X 1','[1','1 2','1 0 /R','0 0 R','1 65536 R','1 -1 R','<< X 1 >>','<< /X NaN >>','<< /X Infinity >>','<< /X %comment\n 1 >>','<< /X <GG> >>','<< /X (unterminated >>','<< /X /F#G0 >>','['*34+'1'+']'*34,' '*65537]:check(reject(lambda:parse(text)))
for text in ['12 0 R','/Font','true','null','3.5']:
    value=parse(text);check(type(value)is({'12 0 R':Ref,'/Font':Name,'true':bool,'null':type(None),'3.5':float}[text]))
base=dict(source=io.BASE+'/qualification/owned.pdf',source_bytes=1,source_SHA256='a'*64,expected_page_count=2,owned_manifest=MANIFEST);check(io.validate_config(base,True))
for key,value in [('source_bytes',True),('source_bytes',1048577),('expected_page_count',True),('expected_page_count',1),('source_SHA256','G'*64),('owned_manifest','data/metadata/other.json'),('faults',True),('faults',{'A':'unknown'})]:
    z=copy.deepcopy(base);z[key]=value;check(reject(lambda:io.validate_config(z,True)))
z=copy.deepcopy(base);z['extra']=1;check(reject(lambda:io.validate_config(z,True)))
z=copy.deepcopy(base);del z['owned_manifest'];check(io.validate_config(z,False));z['faults']={};check(reject(lambda:io.validate_config(z,False)))
for row in records.values():
    check(io.sha(row['path'])==row['SHA256'])
    if 'literal_oracle'in row:check(literal(io.owned(row['path']).read_bytes(),row['literal_oracle']))
jobs=[(name,None,None)for name in records]+[('E1090_control',None,3)]
for role in ['A','B']:
    for fault in sorted(io.FAULTS):jobs.append(('E1090_control',{role:fault},None))
def task(item):
    i,(name,faults,count)=item;return i,flow(root+'/flows',i,name,faults,count)
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:results=dict(pool.map(task,enumerate(jobs)))
for i,(name,faults,count)in enumerate(jobs):
    a=results[i];row=records[name];check(a['all_owned_children_ended'])
    if faults:
        role,fault=next(iter(faults.items()));check(a['primary']is None)
        if fault in ['wrong_runtime_context','runtime_hash_mutation','runtime_dependency_missing','binding_mutation']:
            v=io.read(next(t['result']for t in a['actors']if t['role']==role));check(v['runtime_gate_pass']is False and type(v['graph_callback_entries'])is int and v['graph_callback_entries']==0)
        else:check(a['P0']!='PASS_SCOPED_PROVENANCE')
        continue
    check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['source_identity_after'])
    if count or row.get('expected_contract_refusal'):
        check(a['primary']is None and a['projection']is None);continue
    check(a['complete_contracts_identical']is True and a['projection']['graph_profile_supported']is row['profile'])
    if row['profile']:
        projection=a['projection'];check(projection['all_declared_fonts_supported']is row['supported']and len(projection['font_records'])==row['unique_fonts']and a['primary']is(True if row['supported']else None))
        if 'literal_oracle'in row:expected_ids=sorted(row['literal_oracle']['font_xrefs'])
        else:
            original=io.read('results/E1090/v1/generator.json')['records'][name.removeprefix('E1090_')];expected_ids=[original['font_xref']]
        want=[dict(xref=x,classification='STANDARD_FONT_SUBSTITUTE_DECLARED'if row['supported']else'UNSUPPORTED_FONT_PROFILE')for x in expected_ids];check(projection['font_records']==want)
        for role in ['A','B']:
            record=full_record(a,role);check(validate(record,role,row['count'],s));p=record['private'];check(p['whole_supported_graph_claim']is True and p['private_trace_complete']is True and p['font_programs_decoded']==p['document_text_APIs']==0)
    else:check(a['primary']is None and a['projection']['font_records']is a['projection']['all_declared_fonts_supported']is None)
# Independent hand graph traces for the complete positive controls.
control=results[0];nested=results[1];check(jobs[0][0]=='E1090_control'and jobs[1][0]=='E1090_nested_standard')
for a,forms,edges in [(control,0,0),(nested,1,1)]:
    for role in ['A','B']:
        record=full_record(a,role);p=record['private'];check(len(p['resource_containers'])==forms+1 and len(p['XObject_edges'])==edges and len(p['font_declarations'])==1);check([r['depth']for r in p['resource_containers']]==list(range(forms+1)))
        declaration=p['font_declarations'][0];check(declaration['index']==1 and declaration['xref']==a['projection']['font_records'][0]['xref']and declaration['container_path']==p['resource_containers'][-1]['resource_path']and declaration['alias']in ['/F1','F1','/Fbad','Fbad'])
        for target,key,value in [('common','page_count',True),('common','physical_PDF_page',True),('common','graph_profile_supported',1),('common','all_declared_fonts_supported',1),('private','whole_supported_graph_claim',False),('private','font_programs_decoded',True),('private','document_text_APIs',True)]:
            z=copy.deepcopy(record);z[target][key]=value;check(reject(lambda:validate(z,role,2,s)))
        for mutation in ['missing_declaration','bad_index','bad_xref_type','missing_alias','missing_edges','bad_class','extra_common','reordered_id']:
            if mutation=='missing_edges'and edges==0:continue
            z=copy.deepcopy(record)
            if mutation=='missing_declaration':z['private']['font_declarations']=[]
            elif mutation=='bad_index':z['private']['font_declarations'][0]['index']=999
            elif mutation=='bad_xref_type':z['common']['font_records'][0]['xref']=True
            elif mutation=='missing_alias':z['private']['resource_containers'][-1]['Font_aliases']=[]
            elif mutation=='missing_edges':z['private']['XObject_edges']=[]
            elif mutation=='bad_class':z['common']['font_records'][0]['classification']='GUESS'
            elif mutation=='extra_common':z['common']['extra']=True
            else:z['common']['font_records']*=2
            check(reject(lambda:validate(z,role,2,s)))
io.write(root+'/hand_trace_oracles.json',dict(page_control=dict(containers=1,form_edges=0,declarations=1),nested_standard=dict(containers=2,depths=[0,1],form_edges=1,declarations=1),classification_oracles='Exact standard Helvetica versus invented unembedded font; literal owned resource references, not native or font-program validity.'))
paths=[io.SPEC,io.REG,MANIFEST,'data/metadata/E1091_owned_inputs_v1.json']+[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1091*')if p.is_file()and p.suffix=='.py']+[p.relative_to(R).as_posix()for p in io.owned(root).rglob('*')if p.is_file()]
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text())
io.storage();io.write('data/metadata/E1091_owned_graph_qualification_v1.json',dict(utc=io.now(),status='PASS',checks=checks,owned_PDF_cases=len(records),real_production_flows=len(jobs),both_position_fault_flows=2*len(io.FAULTS),full_typed_canonical_and_private_graph_oracles=True,unchanged_full_actual_context_gates=True,source_document_APIs=0,new_image_calls=0,bindings={p:io.sha(p)for p in sorted(set(paths))}));print('E1091 owned graph/grammar/full ledgers/limits/process/runtimezero-entry qualification PASS; zero real source.')
