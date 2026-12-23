"""Windows job watchdog and bounded binary pipes. No data paths."""
import ctypes as c
from ctypes import wintypes as w
import os
from pathlib import Path
import subprocess as sp
from threading import Thread
from time import monotonic, sleep


def need(ok):
    if not ok:
        raise ValueError


def plain(path):
    p = Path(path).absolute()
    for entry in (p,*p.parents):
        need(not entry.lstat().st_file_attributes & 1024)
    return p


def send(child, value):
    need(child.stdin.write(value)==len(value))
    child.stdin.close()


def drain(child, pipe, limit, result):
    try:
        data = pipe.read(limit+1)
        if len(data)<=limit:
            result.append(data)
        else:
            child.kill()
    except BaseException:
        pass
    finally:
        pipe.close()


def capture(child, cap, watch, ticket=None):
    out,err=[],[]
    readers=[Thread(target=drain,args=(child,pipe,limit,buffer),daemon=True)
             for pipe,limit,buffer in [(child.stdout,cap,out),(child.stderr,0,err)]]
    try:
        for r in readers:
            r.start()
        if ticket is not None:
            send(child,ticket)
        while child.poll() is None or any(r.is_alive() for r in readers):
            watch()
            sleep(.005)
        watch()
        need(child.returncode==0 and err==[b''] and len(out)==1)
        return out[0]
    finally:
        if child.poll() is None:
            child.kill()
        child.wait(timeout=1)


H = w.HANDLE
D = w.DWORD
S = c.c_size_t
Q = c.c_longlong
K = c.WinDLL('kernel32',use_last_error=True)


def api(name, ret, *types):
    f=getattr(K,name)
    f.restype=ret
    f.argtypes=list(types)
    return f


class Basic(c.Structure):
    _fields_=list(zip('process job flags lo hi count affinity priority scheduling'.split(),
                      [Q,Q,D,S,S,D,S,D,D]))


class Limits(c.Structure):
    _fields_=[('basic',Basic),('io',Q*6),('process',S),('job',S),('peak',S),('total',S)]


class Accounting(c.Structure):
    _fields_=list(zip('user kernel user2 kernel2 faults total active terminated'.split(),
                      [Q,Q,Q,Q,D,D,D,D]))


create=api('CreateJobObjectW',H,c.c_void_p,w.LPCWSTR)
close=api('CloseHandle',w.BOOL,H)
assign=api('AssignProcessToJobObject',w.BOOL,H,H)
set_info=api('SetInformationJobObject',w.BOOL,H,c.c_int,c.c_void_p,D)
get_info=api('QueryInformationJobObject',w.BOOL,H,c.c_int,c.c_void_p,D,c.c_void_p)
stop=api('TerminateJobObject',w.BOOL,H,w.UINT)
inside=api('IsProcessInJob',w.BOOL,H,H,c.POINTER(w.BOOL))


def in_job():
    flag=w.BOOL()
    need(inside(H(-1),None,c.byref(flag)))
    return bool(flag.value)


def guarded(cmd, cwd, env, ticket, cpu=30, elapsed=60, memory=256*2**20):
    # Worker waits for stdin ticket. No work or Git subprocess before assignment.
    start=monotonic()
    job=create(None,None)
    need(job)
    worker=None
    success=False
    try:
        lim=Limits()
        lim.basic.flags=0x2000|0x200|0x100|0x4
        lim.basic.job=int(cpu*10**7)
        lim.process=lim.job=memory
        need(set_info(job,9,c.byref(lim),c.sizeof(lim)))
        worker=sp.Popen(cmd,cwd=cwd,env=env,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.PIPE,
                        creationflags=sp.CREATE_NO_WINDOW,close_fds=True)
        need(assign(job,int(worker._handle)))
        def query(k,obj):
            need(get_info(job,k,c.byref(obj),c.sizeof(obj),None))
            return obj
        def watch():
            stats=query(1,Accounting())
            need(monotonic()-start<elapsed and stats.user+stats.kernel<lim.basic.job)
            return stats
        payload=capture(worker,16384,watch,ticket)
        stats=watch()
        # Exit notification can precede the final job accounting update.
        # All descendants must be gone, still subject to the same watchdog.
        while stats.active:
            sleep(.005)
            stats=watch()
        peak=query(9,Limits()).total
        need(stats.active==0 and peak<memory)
        success=True
        return payload,((stats.user+stats.kernel)/10**7,monotonic()-start,peak,stats.total)
    finally:
        if not success:
            stop(job,1)
            if worker is not None and worker.poll() is None:
                worker.kill()
                worker.wait(timeout=1)
        need(close(job))


def publish(directory, value, writer=None):
    # NTFS same-directory rename fails on existing destination. No replacement.
    temp=directory/'staging'
    with temp.open('xb') as stream:
        size=stream.write(value) if writer is None else writer(stream,value)
        need(size==len(value))
        stream.flush()
        os.fsync(stream.fileno())
    need(plain(temp).read_bytes()==value)
    os.rename(temp,directory/'aggregate.json')
