"""Use actual base Python directly; no Windows venv redirector compute child."""
from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,time,json,os

def main():
    ROOT=Path.cwd();script=Path(sys.argv[1]);tag=sys.argv[2];assert script.resolve().is_relative_to(ROOT)
    simulated=float(sys.argv[3]) if len(sys.argv)==4 else None
    if simulated is not None:assert script.as_posix()=='tools/storage_guard_runtime_probe_v1.py' and tag.startswith('OP001_probe_') and 0<simulated<=10
    O=ROOT/'logs/storage_resume_2026_10_03';log=O/(tag+'.log');record=O/(tag+'_guard.json');assert not log.exists() and not record.exists()
    runtime=Path(sys._base_executable);assert runtime.is_file();baseline=datetime.now(timezone.utc).isoformat();start=time.perf_counter();lastcheck=start;lastupdate=start;reason=None;events=[]
    query="""$ErrorActionPreference='Stop'; try {$e=@(Get-WinEvent -FilterHashtable @{LogName='System';Id=154,140;StartTime=[datetime]'BASELINE'} -MaxEvents 100 | Where-Object {$_.ProviderName -in @('disk','Microsoft-Windows-Ntfs','Ntfs')}); ConvertTo-Json -InputObject @($e | Select-Object TimeCreated,ProviderName,Id,Message) -Depth 4} catch {if ($_.FullyQualifiedErrorId -like 'NoMatchingEventsFound*') {'[]'} else {Write-Error $_;exit 3}}""".replace('BASELINE',baseline)
    def inspect():
        q=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',query],capture_output=True,text=True,timeout=15)
        if q.returncode:raise RuntimeError('Storage monitoring failed: '+q.stderr[-1000:])
        return json.loads(q.stdout)
    env=dict(os.environ);venv_site=Path(sys.prefix)/'Lib/site-packages';parts=[str(ROOT)]
    if venv_site.is_dir():parts.append(str(venv_site))
    if env.get('PYTHONPATH'):parts.append(env['PYTHONPATH'])
    env['PYTHONPATH']=os.pathsep.join(parts)
    with log.open('x',encoding='utf-8') as f:
        worker=subprocess.Popen([str(runtime),'-X','utf8','-u',str(script)],stdout=f,stderr=subprocess.STDOUT,cwd=ROOT,env=env)
        print(json.dumps(dict(worker_pid=worker.pid,worker_runtime=str(runtime),script=script.as_posix(),started_utc=baseline,storage_poll_seconds=20,log=log.relative_to(ROOT).as_posix(),direct_base_runtime=True,simulated_stop_seconds=simulated)),flush=True)
        try:
            while worker.poll() is None:
                time.sleep(.25 if simulated is not None else 2)
                if simulated is not None and time.perf_counter()-start>=simulated:reason='qualification_simulated_stop';worker.terminate();break
                if time.perf_counter()-lastcheck>=20:
                    lastcheck=time.perf_counter();events=inspect()
                    if events:reason='new_storage_event';worker.terminate();break
                if time.perf_counter()-lastupdate>=60:lastupdate=time.perf_counter();print(json.dumps(dict(worker_running=True,seconds=time.perf_counter()-start)),flush=True)
            worker.wait(timeout=20)
            if reason is None:
                events=inspect()
                if events:reason='new_storage_event_at_completion'
        except BaseException as e:
            reason='guard_failure: '+repr(e)
            if worker.poll() is None:worker.terminate();worker.wait(timeout=20)
        r=dict(started_utc=baseline,finished_utc=datetime.now(timezone.utc).isoformat(),worker_pid=worker.pid,worker_runtime=str(runtime),worker_returncode=worker.returncode,stop_reason=reason,storage_events=events,seconds=time.perf_counter()-start,script=script.as_posix(),direct_base_runtime=True,site_packages=str(venv_site),simulated_stop_seconds=simulated)
        record.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps(r),flush=True)
        if reason or worker.returncode:sys.exit(1)
if __name__=='__main__':main()
