from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,json,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/E748_'+n+'.json')['bindings'])
out=Path('results/E748/v1');assert not out.exists();out.mkdir(parents=True);rows=[]
for config in load('data/metadata/E748_preregistration.json')['matrix']:
    name=f"P{int(config['proof'])}_I{int(config['probe'])}_R{config['replicate']}";log=out/(name+'.log');start=time.perf_counter()
    with log.open('xb') as stream:
        proc=subprocess.Popen([sys.executable,'-X','utf8','-X','faulthandler','tools/E748_shutdown_worker.py',json.dumps(config)],stdout=stream,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        timeout=False
        try:code=proc.wait(timeout=120)
        except subprocess.TimeoutExpired:timeout=True;proc.kill();code=proc.wait()
    r=dict(utc=datetime.now(timezone.utc).isoformat(),cell=name,config=config,returncode=code,hex_returncode=hex(code),timed_out=timeout,seconds=time.perf_counter()-start,payload_summary_exists=(out/name/'summary.json').exists(),log=log.as_posix(),log_sha256=sha(log));rows.append(r);dump(out/(name+'_exit.json'),r);dump(out/'matrix_checkpoint.json',rows);print(r,flush=True)
    assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<134217728
dump(out/'matrix_exits.json',rows);print('MATRIX_COMPLETE_8_EXIT_RECEIPTS',flush=True)
