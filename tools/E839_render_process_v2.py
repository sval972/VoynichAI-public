"""Owned render with a compressed-output cap checked between communicate polls."""
import subprocess,os,time,hashlib
from tools import E839_io_v2 as io
def run(command,stem,timeout,folder,cap=67108864):
    assert timeout>0 and cap>0
    for suffix in ['_launch.json','_stdout.bin','_stderr.bin']:assert not io.local(stem+suffix).exists()
    env={k:v for k,v in os.environ.items() if k.upper() not in ['PYTHONPATH','PYTHONHOME']};env.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(io.R/'tmp'),TMP=str(io.R/'tmp'),XDG_CACHE_HOME=str(io.R/'cache'))
    launch_utc=io.now();start=time.monotonic();p=subprocess.Popen(command,cwd=io.R,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env);timed=False;capped=False;observed=0
    try:
        io.write(stem+'_launch.json',dict(utc=launch_utc,child_pid=p.pid,parent_pid=os.getpid(),command=command,timeout_seconds=timeout,compressed_output_cap=cap,poll_seconds=.25))
        while True:
            observed=sum(x.stat().st_size for x in io.local(folder).glob('*') if x.is_file())
            if observed>cap:capped=True;p.kill();stdout,stderr=p.communicate();break
            left=timeout-(time.monotonic()-start)
            if left<=0:timed=True;p.kill();stdout,stderr=p.communicate();break
            try:stdout,stderr=p.communicate(timeout=min(.25,left));break
            except subprocess.TimeoutExpired:pass
    finally:
        if p.poll() is None:p.kill();p.wait()
    observed=sum(x.stat().st_size for x in io.local(folder).glob('*') if x.is_file());capped=capped or observed>cap
    out=dict(utc=io.now(),child_pid=p.pid,parent_pid=os.getpid(),command=command,returncode=p.returncode,timeout=timed,output_cap_exceeded=capped,observed_output_bytes=observed,child_ended=p.poll() is not None,seconds=time.monotonic()-start,poll_seconds=.25,project_TEMP_and_cache=True,environment_paths_removed=True)
    for label,b in [('stdout',stdout),('stderr',stderr)]:
        path=stem+'_'+label+'.bin'
        with io.local(path).open('xb') as f:f.write(b)
        try:s=b.decode('utf8');valid=True
        except UnicodeError:s=None;valid=False
        out[label]=s;out[label+'_UTF8_valid']=valid;out[label+'_raw']=dict(path=path,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
    return out
