from pathlib import Path
import os,sys,json,time
mode=os.environ['OP002_PROBE_MODE'];assert mode in ['normal','stop']
O=Path(f'logs/OP002_probe_{mode}_runtime.json');assert not O.exists()
O.write_text(json.dumps(dict(pid=os.getpid(),parent_pid=os.getppid(),executable=sys.executable,base_executable=sys._base_executable,version=sys.version,mode=mode),indent=2)+'\n',encoding='utf-8')
print(dict(actual_probe_pid=os.getpid(),mode=mode),flush=True)
time.sleep(.5 if mode=='normal' else 30)
Path(f'logs/OP002_probe_{mode}_completion.txt').write_text('Probe completed.\n',encoding='utf-8')
