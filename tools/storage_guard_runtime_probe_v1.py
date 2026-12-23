from pathlib import Path
import os,sys,json,time
O=Path('logs/OP001_runtime_probe_v1.json');assert not O.exists()
O.write_text(json.dumps(dict(pid=os.getpid(),parent_pid=os.getppid(),executable=sys.executable,base_executable=sys._base_executable,version=sys.version,working_directory=str(Path.cwd())),indent=2)+'\n',encoding='utf-8')
print(dict(actual_probe_pid=os.getpid()),flush=True);time.sleep(30)
Path('logs/OP001_runtime_probe_unexpected_completion.txt').write_text('Probe was not stopped as intended.\n',encoding='utf-8')
