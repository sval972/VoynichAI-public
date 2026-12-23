from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1093_io as io
from tools.console_ascii_bytes_v1 import emit
flow=sys.argv[1];assert len(sys.argv)==2
ctx,mode=io.flow_parts(flow);assert io.context()==ctx and io.verify()
s=io.read(io.SPEC);fixture=io.read('data/metadata/E1093_owned_fixture.json');folder=io.BASE+'/flows/'+flow
intent=io.read(folder+'/intent.json');assert intent['command']==io.command(flow) and intent['freeze_SHA256']==io.sha(io.FREEZE)
io.write(folder+'/worker_intent.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),context=ctx,mode=mode,interpreter=Path(sys.executable).resolve().as_posix(),runtime_gate_pass=True,fixture_SHA256=fixture['SHA256'],fixture_bytes=fixture['bytes'],freeze_SHA256=io.sha(io.FREEZE),one_write_about_to_follow=True))
entries=[]
def writer(raw):
    entries.append(1)
    if mode=='TEXT':n=sys.stdout.write(raw.decode('ascii'));sys.stdout.flush()
    else:n=sys.stdout.buffer.write(raw);sys.stdout.buffer.flush()
    return n
n=emit(s['fixture'],fixture['SHA256'],s['payload_cap'],writer)
assert len(entries)==1
io.write(folder+'/worker_terminal.json',dict(utc=io.now(),pid=os.getpid(),context=ctx,mode=mode,writer_callback_entries=len(entries),input_bytes_written=n,normal_worker_end=True))
