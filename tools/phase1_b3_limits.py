"""Bound the single Java child and charge its own CPU separately from Python."""
import ctypes as ct
from ctypes import wintypes as wt
import subprocess
from time import monotonic,sleep
from tools.E282_process_memory import MemoryCounters


def java_run(cmd,folder):
    kernel=ct.WinDLL("kernel32",use_last_error=True)
    psapi=ct.WinDLL("psapi",use_last_error=True)
    def api(dll,name,ret,*args):
        f=getattr(dll,name);f.restype=ret;f.argtypes=list(args)
        return f
    handle=wt.HANDLE
    class Basic(ct.Structure):
        _fields_=[("process_time",ct.c_longlong),("job_time",ct.c_longlong),("flags",wt.DWORD),
                  ("minws",ct.c_size_t),("maxws",ct.c_size_t),("processes",wt.DWORD),("affinity",ct.c_size_t),
                  ("priority",wt.DWORD),("schedule",wt.DWORD)]
    class Extended(ct.Structure):
        _fields_=[("basic",Basic),("io",ct.c_ulonglong*6),("process_memory",ct.c_size_t),("job_memory",ct.c_size_t),
                  ("peak_process",ct.c_size_t),("peak_job",ct.c_size_t)]
    def ok(v):
        if not v:raise ct.WinError(ct.get_last_error())
        return v
    job=ok(api(kernel,"CreateJobObjectW",handle,ct.c_void_p,wt.LPCWSTR)(None,None))
    p=None
    try:
        lim=Extended()
        lim.basic.flags=0x2000|0x100|0x2
        lim.basic.process_time=60*10_000_000
        lim.process_memory=512*1024**2
        ok(api(kernel,"SetInformationJobObject",wt.BOOL,handle,ct.c_int,ct.c_void_p,wt.DWORD)(job,9,ct.byref(lim),ct.sizeof(lim)))
        started=monotonic()
        p=subprocess.Popen(cmd,cwd=folder,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        ok(api(kernel,"AssignProcessToJobObject",wt.BOOL,handle,handle)(job,int(p._handle)))
        mem=api(psapi,"GetProcessMemoryInfo",wt.BOOL,handle,ct.c_void_p,wt.DWORD)
        peak=0
        while p.poll() is None:
            m=MemoryCounters();m.cb=ct.sizeof(m)
            ok(mem(int(p._handle),ct.byref(m),m.cb))
            peak=max(peak,m.PeakWorkingSetSize)
            if peak>512*1024**2 or monotonic()-started>120:raise RuntimeError("Java resource limit")
            sleep(.05)
        if p.returncode!=0:raise RuntimeError("bounded Java process failed")
        times=[ct.c_ulonglong() for _ in range(4)]
        ok(api(kernel,"GetProcessTimes",wt.BOOL,handle,*[ct.c_void_p]*4)(int(p._handle),*[ct.byref(t) for t in times]))
        return dict(cpu_seconds=(times[2].value+times[3].value)/1e7,sampled_peak_bytes=peak,
                    hard_committed_bytes=lim.process_memory)
    finally:
        if p is not None and p.poll() is None:p.kill();p.wait()
        ok(api(kernel,"CloseHandle",wt.BOOL,handle)(job))
