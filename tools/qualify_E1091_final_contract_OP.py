from pathlib import Path
import sys,copy,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1091_io as io
from tools.E1091_qualification_helpers import reject
from tools.E1091_final_contract import verify_audit,save_final,render,public
manifest='data/metadata/E1091_owned_code_manifest_v1.json';assert io.verify(manifest);root=io.BASE+'/qualification/final_contract_v1';io.owned(root).mkdir(exist_ok=False);checks=0
def check(v):
    global checks
    assert v;checks+=1
g=io.guard('OP_E1091_owned_graph_smoke_v1');expected='tools/smoke_E1091_owned_graphs_OP.py';cases=[]
for i in [0,1,2]:
    folder=io.BASE+'/qualification/smoke_v1/'+str(i);a=io.read(folder+'/audit.json');a.update(creator_pid=g['worker_pid'],config=folder+'/config.json');c=io.read(a['config']);s=dict(io.read(io.SPEC),**{k:c[k]for k in ['source','source_bytes','source_SHA256','expected_page_count']});check(verify_audit(a,g,s,expected,True));cases.append((a,s));out=root+'/positive_'+str(i)+'.json';check(save_final(out,a)==io.sha(out)and io.read(out)==a);check(reject(lambda:save_final(out,a)))
a,s=cases[1];mutants=[]
for key,value in [('primary',False),('primary',1),('creator_pid',True),('all_owned_children_ended',1),('source_identity_after',1),('complete_contracts_identical',False),('projection',None),('actors',[]),('utc','0000')]:
    z=copy.deepcopy(a);z[key]=value;mutants.append((z,g,s))
for key,value in [('script','tools/other.py'),('worker_returncode',True),('worker_returncode',1),('storage_events',['bad']),('stop_reason','bad'),('worker_pid',True),('started_utc','9999'),('finished_utc','0000')]:
    z=copy.deepcopy(g);z[key]=value;mutants.append((a,z,s))
for roleindex in [0,1]:
    for key,value in [('success',1),('result','results/E1091/v1/absent.json'),('terminal','results/E1091/v1/absent_terminal.json')]:
        z=copy.deepcopy(a);z['actors'][roleindex][key]=value;mutants.append((z,g,s))
for key,value in [('source_SHA256','0'*64),('source_bytes',1),('expected_page_count',3)]:
    z=copy.deepcopy(s);z[key]=value;mutants.append((a,g,z))
z=copy.deepcopy(a);path=next(iter(z['bindings']));z['bindings'][path]='0'*64;mutants.append((z,g,s))
for i,(left,guard,spec)in enumerate(mutants):
    out=root+'/rejected_'+str(i)+'.json'
    def attempt():
        verify_audit(left,guard,spec,expected,True);save_final(out,left)
    check(reject(attempt));check(not io.owned(out).exists())
# Complete runtime-refusal and required-actor failures never become normal final.
fault_guard=io.guard('OP_E1091_owned_graph_qualification_v1');fault_script='tools/qualify_E1091_owned_graphs_OP.py'
for folder in(io.owned(io.BASE+'/qualification/full_controls_v1/flows')).iterdir():
    c=io.read(folder.relative_to(R).as_posix()+'/config.json')
    if any(v in ['wrong_runtime_context','runtime_hash_mutation','runtime_dependency_missing','binding_mutation','missing','deadline']for v in c.get('faults',{}).values()):
        z=io.read(folder.relative_to(R).as_posix()+'/audit.json');z.update(creator_pid=fault_guard['worker_pid'],config=folder.relative_to(R).as_posix()+'/config.json');spec=dict(s,**{k:c[k]for k in ['source','source_bytes','source_SHA256','expected_page_count']});check(reject(lambda:verify_audit(z,fault_guard,spec,fault_script,True)))
for left,spec in cases:
    raw=render(left,spec);check(type(raw)is bytes and len(raw)<=spec['view_cap']);payload=len(__import__('json').dumps(public(left,spec),ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii'));check(render(left,dict(spec,summary_payload_cap=payload,view_cap=len(raw)))==raw);check(reject(lambda:render(left,dict(spec,summary_payload_cap=payload-1))));check(reject(lambda:render(left,dict(spec,view_cap=len(raw)-1))))
paths=['tools/E1091_final_contract.py','tools/qualify_E1091_final_contract_OP.py','tools/E1091_contract.py','tools/E1091_io.py','tools/E1089_pair_links.py',manifest,'data/metadata/E1091_owned_graph_qualification_v1.json','logs/storage_resume_2026_10_03/OP_E1091_owned_graph_smoke_v1_guard.json']+[p.relative_to(R).as_posix()for p in io.owned(root).rglob('*')if p.is_file()]
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text())
io.storage();io.write('data/metadata/E1091_final_contract_qualification_v1.json',dict(utc=io.now(),status='PASS',checks=checks,real_owned_production_records=True,original_guard_script_PID_time_source_ledger_links=True,exclusive_write_strict_reread=True,whole_summary_boundaries=True,source_document_APIs=0,bindings={p:io.sha(p)for p in paths}));print('E1091 whole final/source/actor/guard/ledger links/exclusive-save/summary bounds PASS; no real source.')
