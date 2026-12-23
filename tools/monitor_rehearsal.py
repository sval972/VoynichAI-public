"""Harmless real-launcher fault and cap exercises. Never imports the E2401 driver."""
import ctypes,json,platform,subprocess,sys,tempfile,time
from ctypes import wintypes
from pathlib import Path
from tools.E282_process_memory import MemoryCounters,memory
from tools.monitored_study_pass import run

def diagnostics():
    class Basic(ctypes.Structure):
        _fields_=MemoryCounters._fields_[:-1]
    records=[]
    for struct in (Basic,MemoryCounters):
        for typed in (False,True):
            k=ctypes.WinDLL("kernel32",use_last_error=True)
            p=ctypes.WinDLL("psapi",use_last_error=True)
            if typed:
                k.GetCurrentProcess.restype=wintypes.HANDLE
                p.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(struct),wintypes.DWORD]
                p.GetProcessMemoryInfo.restype=wintypes.BOOL
            info=struct();info.cb=ctypes.sizeof(info)
            handle=k.GetCurrentProcess()
            ctypes.set_last_error(0)
            ok=p.GetProcessMemoryInfo(handle,ctypes.byref(info),info.cb)
            error=ctypes.get_last_error()
            records.append(dict(bytes=info.cb,typed=typed,handle=handle,success=bool(ok),
                                immediate_error=error,peak=info.PeakWorkingSetSize))
    return records

def exercise(case,folder):
    count=0
    def sample():
        nonlocal count
        count+=1
        if case=="read_before" or (case=="read_after" and count>=2):raise ctypes.WinError(6)
        return memory()
    def work():
        payload=bytearray(32*1024**2)
        for i in range(0,len(payload),4096):payload[i]=1
        time.sleep(.4)
        return dict(touched=sum(payload))
    peak=memory()["peak_working_set_bytes"]
    limit=peak+8*1024**2 if case=="cap" else 512*1024**2
    run(folder,case,work,reader=sample,memory_cap=limit)

def rehearsal():
    data=dict(python=sys.version,executable=sys.executable,platform=platform.platform(),
              api=diagnostics(),typed_original=memory(),cases={})
    with tempfile.TemporaryDirectory(dir="tmp") as dirname:
        folder=Path(dirname)
        for case,exitcode in (("success",0),("read_before",3),("read_after",3),("cap",4)):
            p=subprocess.run([sys.executable,"-m","tools.monitor_rehearsal",case,dirname],capture_output=True)
            started=(folder/(case+".started")).exists();finished=(folder/(case+".json")).exists()
            fp=folder/(case+".fault.json")
            reason=json.loads(fp.read_bytes()) if fp.exists() else None
            assert (p.returncode,started,finished)==(exitcode,case!="read_before",case=="success"),(case,p.stderr)
            if case=="success":
                assert not reason and json.loads((folder/"success.json").read_bytes())["touched"]==8192
            else:
                assert reason["phase"]==("before_marker" if case=="read_before" else "running")
                assert reason["reason"]==("memory_cap" if case=="cap" else "memory_read_failed")
            data["cases"][case]=dict(exit=exitcode,started=started,finished=finished,fault=reason)
    return data

if __name__=="__main__":
    if len(sys.argv)==3:exercise(sys.argv[1],sys.argv[2])
    else:
        out=Path("results/preparation/typed_monitor_rehearsal.json")
        record=rehearsal()
        with out.open("x") as f:json.dump(record,f,indent=2)
