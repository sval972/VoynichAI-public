from pathlib import Path
import sys,os,time,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1088_io as io
from tools.E1087_runtime import gated
role,config,dest=sys.argv[1:4];owned=sys.argv[4:]==['OWNED'];assert role in ['A','B'];c=io.read(config);s=io.read(io.SPEC);fault=c.get('faults',{}).get(role)if owned else None
if owned:io.owned(config);io.owned(dest);io.owned(c['source']);manifest=io.OWNED_MANIFEST;count=c['owned_page_count']
else:
    assert config==io.BASE+'/analysis_config.json'and dest==io.BASE+'/run/'+role+'.json'and all(c[k]==s[k]for k in ['source','source_bytes','source_SHA256']);io.guard('OP_E1088_launch_gate_v1');manifest=io.FREEZE;count=s['expected_page_count']
assert io.bindings(manifest)
if fault=='failure':raise RuntimeError('OWNED worker failure')
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(120)
cap=copy.deepcopy(io.runtime_capsule('bundled'))
if fault=='wrong_runtime_context':cap=io.runtime_capsule('controller')
if fault=='runtime_hash_mutation':next(v for v in cap['records']if v['path']!=cap['interpreter'])['sha256']='0'*64
if fault=='runtime_dependency_missing':cap['records'].pop(next(i for i,v in enumerate(cap['records'])if v['path']!=cap['interpreter']))
entries=[]
def callback():
    entries.append(True);assert io.sha(c['source'])==c['source_SHA256']and io.local(c['source']).stat().st_size==c['source_bytes'];sys.path.insert(0,str(io.local(s['MuPDF_target'])))
    if role=='A':from tools.E1088_reader_A import extract
    else:from tools.E1088_reader_B import extract
    status='COMPLETE';projection=None;error=None
    try:
        projection=extract(io.local(c['source']),count)
        if fault=='wrong_page':projection['physical_PDF_page']=1
        if fault=='wrong_count':projection['page_count']+=1
        if fault=='non_text':projection['text']=1
        if fault=='empty':projection['text']=''
        if fault=='oversize_text':projection['text']='OWNED WHOLE WINDOW '*2048
        assert len(json.dumps(projection,ensure_ascii=True).encode('ascii'))<s['private_result_cap']-2048
    except Exception as e:status='CONTRACT_REFUSAL';projection=None;error=type(e).__name__
    assert io.sha(c['source'])==c['source_SHA256'];return dict(status=status,projection=projection,private_error_class=error)
gate_result=gated(cap,'bundled',callback)
if gate_result['gate_pass']:value=gate_result['value']
else:value=dict(status='RUNTIME_GATE_REFUSAL',projection=None,private_error_class=gate_result['private_error_class'])
assert len(entries)==gate_result['callback_entries'];ledger=dest+'.ledger.json';payload=dict(**value,runtime_gate_pass=gate_result['gate_pass'],reader_callback_entries=len(entries),physical_text_completeness='NOT_VERIFIED',unselected_page_text_APIs_called=False,parser_internal_activity='NOT_TRACED');io.write(ledger,payload);io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),status=value['status'],projection=value['projection'],source_SHA256=c['source_SHA256'],runtime_gate_pass=gate_result['gate_pass'],reader_callback_entries=len(entries),ledger=dict(path=ledger,SHA256=io.sha(ledger))))
