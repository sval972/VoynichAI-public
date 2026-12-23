from pathlib import Path
import sys,os,copy,time,importlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1091_io as io
role,config,dest=sys.argv[1:4];owned=sys.argv[4:]==['OWNED'];assert role in ['A','B'];c=io.read(config);assert io.validate_config(c,owned);s=io.read(io.SPEC);fault=c.get('faults',{}).get(role)if owned else None
if owned:io.owned(config);io.owned(dest);io.owned(c['source']);manifest=c['owned_manifest']
else:
    assert config==io.BASE+'/source_config.json'and dest==io.BASE+'/source_run/'+role+'.json'and all(c[k]==s[k]for k in ['source','source_bytes','source_SHA256','expected_page_count']);io.guard('OP_E1091_launch_gate_v1');manifest=io.FREEZE
gate=False;error=None
try:
    assert io.verify(manifest,'bundled')
    if fault in ['wrong_runtime_context','runtime_hash_mutation','runtime_dependency_missing']:
        caps=io.read('data/metadata/E1087_code_freeze.json')['context_capsules'];cap=copy.deepcopy(caps['controller'if fault=='wrong_runtime_context'else'bundled'])
        if fault=='runtime_hash_mutation':cap['records'][-1]['sha256']='0'*64
        if fault=='runtime_dependency_missing':cap['records'].pop()
        assert io.parent.gate(cap,'bundled')
    if fault=='binding_mutation':assert io.parent.verify_map({io.SPEC:'0'*64})
    gate=True
except Exception as e:error=type(e).__name__
if fault=='failure':raise RuntimeError('OWNED actor failure')
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(120)
entries=0;status='RUNTIME_GATE_REFUSAL';projection=None;private=None
if gate:
    entries=1;assert io.local(c['source']).stat().st_size==c['source_bytes']and io.sha(c['source'])==c['source_SHA256'];sys.path.insert(0,str(io.local(s['MuPDF_target'])));status='COMPLETE'
    try:
        value=importlib.import_module('tools.E1091_graph_'+role).inspect(io.local(c['source']),c['expected_page_count'],s);projection=value['common'];private=value['private']
        if fault=='canonical_mutation':projection=copy.deepcopy(projection);projection['font_records']=[dict(xref=True,classification='STANDARD_FONT_SUBSTITUTE_DECLARED')]
        if fault=='private_index_mutation'and private['font_declarations']:private=copy.deepcopy(private);private['font_declarations'][0]['index']=999
        if fault=='private_trace_mutation':private=copy.deepcopy(private);private['whole_supported_graph_claim']=not private['whole_supported_graph_claim']
        assert len(json.dumps(dict(projection=projection,private=private),ensure_ascii=True,allow_nan=False).encode('ascii'))<=s['private_result_cap']-2048
    except OSError:raise
    except Exception as e:status='CONTRACT_REFUSAL';projection=None;private=None;error=type(e).__name__
    assert io.sha(c['source'])==c['source_SHA256']
ledger=dest+'.ledger.json';io.write(ledger,dict(status=status,projection=projection,private=private,private_error_class=error,runtime_gate_pass=gate,graph_callback_entries=entries));io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,source_SHA256=c['source_SHA256'],runtime_gate_pass=gate,graph_callback_entries=entries,ledger=dict(path=ledger,SHA256=io.sha(ledger))))
