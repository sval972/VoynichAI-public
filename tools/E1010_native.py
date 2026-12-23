"""Bounded opaque stdout/stderr capture. Never decode participant bytes."""
from pathlib import Path
import subprocess,threading,os,hashlib,time,json
R=Path(__file__).resolve().parents[1]

def run(command,stem,cap,errcap,timeout):
 stem=(R/stem).resolve()
 if not stem.is_relative_to(R/'results/E1010/v1')or type(cap)is not int or cap<0 or type(errcap)is not int or errcap<1 or timeout<=0:raise ValueError('runner scope')
 paths=[Path(str(stem)+s)for s in ['_stdout.bin','_stderr.bin','_terminal.json']]
 if any(p.exists()for p in paths):raise ValueError('occupied native output')
 env={k:v for k,v in os.environ.items()if k.upper()not in ('PYTHONPATH','PYTHONHOME')};env.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(R/'tmp'),TMP=str(R/'tmp'),XDG_CACHE_HOME=str(R/'cache'))
 start=time.monotonic();p=subprocess.Popen(command,cwd=R,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 state={'stdout_overflow':False,'stderr_overflow':False};errors=[]
 def drain(pipe,path,limit,label):
  try:
   count=0
   with path.open('xb')as f:
    while True:
     b=pipe.read(min(4096,limit-count+1))
     if not b:break
     f.write(b);count+=len(b)
     if count>limit:
      state[label+'_overflow']=True
      if p.poll()is None:p.kill()
      break
  except BaseException as e:
   errors.append(type(e).__name__)
   if p.poll()is None:p.kill()
  finally:pipe.close()
 threads=[threading.Thread(target=drain,args=(p.stdout,paths[0],cap,'stdout')),threading.Thread(target=drain,args=(p.stderr,paths[1],errcap,'stderr'))]
 for t in threads:t.start()
 timed=False
 try:p.wait(timeout=timeout)
 except subprocess.TimeoutExpired:timed=True;p.kill();p.wait()
 finally:
  if p.poll()is None:p.kill();p.wait()
  for t in threads:t.join(2)
 if any(t.is_alive()for t in threads):raise RuntimeError('native reader did not end')
 receipt=dict(command=command,parent_pid=os.getpid(),child_pid=p.pid,returncode=p.returncode,timeout=timed,child_ended=p.poll()is not None,elapsed_seconds=time.monotonic()-start,**state,capture_errors=errors,raw_not_decoded=True,project_TEMP_and_cache=True)
 for label,path in zip(('stdout','stderr'),paths):receipt[label]=dict(path=path.relative_to(R).as_posix(),bytes=path.stat().st_size,SHA256=hashlib.sha256(path.read_bytes()).hexdigest())
 with paths[2].open('x',encoding='ascii')as f:json.dump(receipt,f,indent=2);f.write('\n')
 return receipt
