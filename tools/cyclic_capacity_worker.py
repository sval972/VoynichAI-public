"""One controlled worker. Input is a supplied array of sign stretches, never a data path."""
import ctypes
import json
import os
import sys

MEMORY=1024**3


def limit_memory():
    if os.name!="nt":
        import resource
        resource.setrlimit(resource.RLIMIT_AS,(MEMORY,MEMORY))
        return
    from ctypes import wintypes as w
    class BASIC(ctypes.Structure):
        _fields_=[("process_time",ctypes.c_int64),("job_time",ctypes.c_int64),("flags",w.DWORD),
                  ("min_ws",ctypes.c_size_t),("max_ws",ctypes.c_size_t),("active",w.DWORD),
                  ("affinity",ctypes.c_size_t),("priority",w.DWORD),("scheduling",w.DWORD)]
    class EXT(ctypes.Structure):
        _fields_=[("basic",BASIC),("io",ctypes.c_uint64*6),("process_limit",ctypes.c_size_t),
                  ("job_limit",ctypes.c_size_t),("peak_process",ctypes.c_size_t),("peak_job",ctypes.c_size_t)]
    kernel=ctypes.WinDLL("kernel32",use_last_error=True)
    create=kernel.CreateJobObjectW
    create.argtypes=[ctypes.c_void_p,w.LPCWSTR];create.restype=w.HANDLE
    job=create(None,None)
    block=EXT();block.basic.flags=0x100;block.process_limit=MEMORY
    info=kernel.SetInformationJobObject
    info.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD]
    apply=kernel.AssignProcessToJobObject;apply.argtypes=[w.HANDLE,w.HANDLE]
    if not (job and info(job,9,ctypes.byref(block),ctypes.sizeof(block)) and apply(job,w.HANDLE(-1))):
        raise OSError(ctypes.get_last_error(),"could not enforce registered process memory limit")


def main():
    from tools.cyclic_capacity import optimize
    from tools.audit_cyclic_capacity import verify_interval, verify_witness
    limit_memory()
    data=json.load(sys.stdin)
    s=data["stretches"]; ghost=data["invisible"]
    if data["role"]=="producer": result=optimize(s,ghost)
    elif data["role"]=="auditor":
        r=data["result"]
        check=verify_interval(s,r["classes"],r["lower"],r["upper"],invisible=ghost)
        replay=check["replay"]
        assert verify_witness(s,replay["cycles"],invisible=ghost)==replay["lower"]
        result=check
    else:raise ValueError("Unknown worker")
    sys.stdout.write(json.dumps(result,separators=(",",":")))

if __name__=="__main__":main()
