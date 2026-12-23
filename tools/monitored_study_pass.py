"""Typed Windows monitor. Probe synchronously before creating a study start marker."""
import json,os,threading,time,traceback
from pathlib import Path
from tools.E282_process_memory import memory

def save(path,obj):
    with path.open("xb") as f:
        f.write((json.dumps(obj,sort_keys=True,allow_nan=False)+"\n").encode())
        f.flush()
        os.fsync(f.fileno())

def run(folder,name,task,*,reader=memory,memory_cap=512*1024**2,cpu_cap=300):
    folder=Path(folder)
    start=time.process_time()
    stop=threading.Event()
    fault=folder/(name+".fault.json")
    marker=folder/(name+".started")
    if marker.exists() or fault.exists():raise RuntimeError("pass already attempted")
    def probe(phase):
        try:values=reader()
        except OSError as e:
            save(fault,dict(reason="memory_read_failed",phase=phase,winerror=e.winerror if hasattr(e,"winerror") else None,error=str(e)))
            os._exit(3)
        cpu=time.process_time()-start
        if values["peak_working_set_bytes"]>memory_cap or cpu>cpu_cap:
            save(fault,dict(reason="memory_cap" if values["peak_working_set_bytes"]>memory_cap else "cpu_cap",
                            phase=phase,memory=values,cpu=cpu))
            os._exit(4)
        return values
    initial=probe("before_marker")
    save(marker,dict(initial=initial,pid=os.getpid()))
    def watch():
        while not stop.wait(.1):probe("running")
    worker=threading.Thread(target=watch,daemon=True)
    worker.start()
    try:record=task()
    except Exception:
        stop.set();worker.join()
        save(fault,dict(reason="software_or_integrity",error=traceback.format_exc()))
        raise
    stop.set();worker.join()
    final=probe("before_result")
    save(folder/(name+".json"),record)
    save(folder/(name+".resources.json"),dict(initial=initial,final=final,cpu_seconds=time.process_time()-start))
