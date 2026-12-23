from pathlib import Path
import sys,os,time,importlib,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1095_io as io
role,config,dest=sys.argv[1:4];owned=sys.argv[4:]==['OWNED'];assert role in ['A','B'];c=io.read(config);source=c['source'];s=io.read(io.SPEC)
if owned:assert all(io.local(p).is_relative_to(io.local(io.BASE+'/qualification')) for p in [config,dest,source])
else:assert config==io.BASE+'/analysis_config.json' and dest==io.BASE+'/run/'+role+'.json'
fault=c.get('faults',{}).get(role) if owned else None
if fault=='failure':sys.exit(17)
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(2)
status='COMPLETE';projection=None;err=None;entries=0;gate_pass=False
try:
    if owned:
        pins=rt=cap=None
        if fault=='binding_mutation':pins=copy.deepcopy(io.read(io.OWNED)['bindings']);pins[next(iter(pins))]='0'*64
        if fault in ['runtime_hash_mutation','runtime_dependency_missing']:
            rt=copy.deepcopy(io.read(io.OWNED)['runtime_files'])
            if fault=='runtime_hash_mutation':rt[0]['sha256']='0'*64
            else:rt.pop()
        if fault=='wrong_runtime_context':cap=io.read('data/metadata/E1087_code_freeze.json')['context_capsules']['bundled']
        io.verify(io.OWNED,pins,rt,cap)
    else:io.verify();io.guard('OP_E1095_launch_gate_v1')
    gate_pass=True
except Exception as e:
    if not owned:raise
    status='PRE_READ_GATE_REFUSAL';err=type(e).__name__
assert io.local(source).stat().st_size==c['source_bytes']<=s['body_cap'] and io.sha(source)==c['source_SHA256']
if gate_pass:
    try:
        entries+=1;raw=io.local(source).read_bytes();projection=importlib.import_module('tools.E1095_projection_'+role).inspect(raw,s)
    except Exception as e:status='CONTRACT_REFUSAL';err=type(e).__name__
assert io.sha(source)==c['source_SHA256']
if fault=='disagreement' and projection is not None:projection=dict(projection,primary=not projection['primary'])
assert len(json.dumps(dict(status=status,projection=projection),ensure_ascii=True).encode('ascii'))<=s['private_result_cap']
ledger=dest[:-5]+'_ledger.json';io.write(ledger,dict(status=status,projection=projection))
io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,private_error_class=err,source_identity_after=True,ledger=dict(path=ledger,SHA256=io.sha(ledger)),runtime_gate_pass=gate_pass,reader_callback_entries=entries))
