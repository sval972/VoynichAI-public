from pathlib import Path
import sys,copy,hashlib,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1093_io as io
from tools.E1093_flow_contract import assess,process
io.guard('OP_E1093_owned_qualification_v2');q=io.read('data/metadata/E1093_owned_qualification_v2.json');assert q['status']=='PASS' and io.verify_map(q['bindings'])
s=io.read(io.SPEC);f=io.read('data/metadata/E1093_owned_fixture.json');raw=io.local(s['fixture']).read_bytes();checks=0
def check(v):
    global checks
    assert v;checks+=1
for flow in s['actual_flow_order']:
    ctx,mode=flow.split('_');out=raw if mode=='BINARY' else b'OWNED E1093 START\r\nA B C\r\nEMPTY NEXT\r\n\r\nCRLF NEXT\r\r\nLF-END\r\nOWNED E1093 END\r\n'
    e=dict(tool='exec_command',args=dict(cmd=io.command(flow),max_output_tokens=2000,yield_time_ms=30000),result=dict(exit_code=0,output=out.decode('ascii'),wall_time_seconds=1.0))
    a=assess(e,flow);check(a['profile_match'] is True and a['A']==a['B'])
    z=copy.deepcopy(e);z['result']['output']+='X';check(assess(z,flow)['profile_match'] is False)
    for key,value in [('exit_code',True),('exit_code',1),('session_id',5),('output',True),('wall_time_seconds',True),('extra','OTHER')]:
        z=copy.deepcopy(e);z['result'][key]=value;check(assess(z,flow)['profile_match'] is None)
    i=dict(utc='2026-10-23T10:00:00+00:00',flow=flow,command=io.command(flow),freeze_SHA256='a'*64)
    w=dict(utc='2026-10-23T10:00:01.100000+00:00',pid=101,parent_pid=100,context=ctx,mode=mode,interpreter='OWNED_INTERPRETER',runtime_gate_pass=True,fixture_SHA256=f['SHA256'],fixture_bytes=f['bytes'],freeze_SHA256='a'*64,one_write_about_to_follow=True)
    t=dict(utc='2026-10-23T10:00:01.200000+00:00',pid=101,context=ctx,mode=mode,writer_callback_entries=1,input_bytes_written=f['bytes'],normal_worker_end=True)
    clock=dict(current_time='2026-10-23 10:00:01 UTC')
    def run(i,w,t,clock):return process(i,w,t,clock,flow,f['SHA256'],f['bytes'],'a'*64,'OWNED_INTERPRETER')
    check(run(i,w,t,clock))
    for index,key,value in [(0,'command','OTHER'),(0,'flow','OTHER'),(0,'freeze_SHA256','b'*64),(0,'utc','2026-10-23T10:00:03+00:00'),(1,'runtime_gate_pass',1),(1,'pid',True),(1,'parent_pid',True),(1,'fixture_SHA256','b'*64),(1,'fixture_bytes',True),(1,'interpreter','OTHER'),(1,'context','OTHER'),(1,'mode','OTHER'),(2,'writer_callback_entries',True),(2,'input_bytes_written',True),(2,'normal_worker_end',1),(2,'pid',102),(2,'utc','2026-10-23T10:00:03+00:00'),(3,'current_time','2026-10-23 09:59:59 UTC')]:
        v=[copy.deepcopy(x) for x in [i,w,t,clock]];v[index][key]=value
        try:run(*v);accepted=True
        except Exception:accepted=False
        check(not accepted)
paths=['tools/E1093_flow_contract.py','tools/E1093_lifecycle.py','tools/qualify_E1093_flow_OP.py','data/metadata/E1093_owned_qualification_v2.json']
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text())
io.write('data/metadata/E1093_flow_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,owned_complete_vs_incompatible_vs_malformed_cases=True,process_type_PID_context_time_and_clock_resolution_controls=True,source_APIs=0,actual_tool_flows=0,bindings={p:io.sha(p) for p in paths}))
print('E1093 complete/incompatible/malformed return and process metadata controls PASS',checks,'checks; zero actual flows/source.')
