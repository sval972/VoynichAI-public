from pathlib import Path
import sys,os,time,importlib,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1100_io as io
def run(role,config,dest,owned=False):
    c=io.read(config);p=c['problem'];fault=c.get('faults',{}).get(role) if owned else None
    if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
    else:assert c==dict(problem=io.read(io.SPEC)) and config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json'
    if fault=='failure':return 17
    if fault=='missing':return 0
    if fault=='deadline':time.sleep(2)
    status='COMPLETE';projection=None;error=None;entries=0;gate_pass=False
    try:
        if owned:
            pins=None;cap=None
            if fault=='binding_mutation':pins=copy.deepcopy(io.read(io.OWNED)['bindings']);pins[next(iter(pins))]='0'*64
            if fault in ['wrong_runtime_context','runtime_hash_mutation','runtime_dependency_missing']:
                cap=copy.deepcopy(io.read(io.PROFILE)['profile'])
                if fault=='wrong_runtime_context':cap['roles'].reverse()
                if fault=='runtime_hash_mutation':cap['runtime_records'][0]['sha256']='0'*64
                if fault=='runtime_dependency_missing':cap['runtime_records'].pop()
            io.verify(io.OWNED,pins,cap)
        else:io.inputs()
        gate_pass=True
        gate_before=io.LAST_GATE
    except Exception as e:
        if not owned:raise
        status='PRE_READ_GATE_REFUSAL';error=type(e).__name__
    if gate_pass:
        io.validate(p,owned)
        try:
            entries+=1;assert io.local(p['raw']).stat().st_size<=p['raw_cap'];raw=io.local(p['raw']).read_bytes()
            parser=importlib.import_module('tools.E1000_frame_'+role);envelope=parser.parse(raw) if role=='A' else parser.decode(raw)
            projection=importlib.import_module('tools.E1100_selector_'+role).project(envelope,p['call'])
        except Exception as e:status='CONTRACT_REFUSAL';error=type(e).__name__
    try:
        io.after(p)
        if gate_pass:io.verify(io.OWNED if owned else io.FREEZE)
        same=True
    except Exception:same=False
    if fault=='disagreement' and projection is not None:projection=dict(projection,selected_URL='OWNED_DIFFERENT')
    lp=dest[:-5]+'_ledger.json';io.write(lp,dict(status=status,projection=projection))
    io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,ledger=dict(path=lp,SHA256=io.sha(lp)),inputs_identity_after=same,private_error_type=error,runtime_gate_pass=gate_pass,reader_callback_entries=entries,runtime_gate_before=gate_before if gate_pass else None,runtime_gate_after=io.LAST_GATE if gate_pass else None))
    return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
