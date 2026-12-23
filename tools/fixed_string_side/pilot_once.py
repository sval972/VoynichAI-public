"""Original Git pilot, one isolated child. A reproduction cannot recover the original exit."""
import ctypes as c
import hashlib,json,os,subprocess,sys,time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
REV='83c5ed39c1c7d1e927fd34205fb3a7f59bbe5002'
BINARY='85b71d8c6ec1905935f74be0c9869aae198d00e98f39df699ec66f9c5a84cecd'
OUT=ROOT/'results/preparation/fixed_pilot_check'
WORK=ROOT/'tmp/fixed_pilot_original_83c5ed'
P='tools/fixed_string_bound/'
NAMES='producer checker batch audit_batch synthetic'.split()


class PM(c.Structure):
    _fields_=[('cb',c.c_uint32),('faults',c.c_uint32),('peak',c.c_size_t),('other',c.c_size_t*7)]


def cpu(handle):
    vals=[c.c_ulonglong() for i in range(4)]
    assert c.windll.kernel32.GetProcessTimes(handle,*(c.byref(v) for v in vals))
    return (vals[2].value+vals[3].value)/10**7


def sample(handle):
    pm=PM()
    pm.cb=c.sizeof(pm)
    assert c.windll.psapi.GetProcessMemoryInfo(handle,c.byref(pm),pm.cb)
    return cpu(handle),pm.peak


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name,obj):
    with (OUT/name).open('x',encoding='ascii',newline='\n') as f:
        json.dump(obj,f,sort_keys=True,indent=1)


def main():
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    assert sys.version_info[:3]==(3,13,15) and sha(Path(sys.executable))==BINARY
    assert ROOT==Path.cwd() and WORK.resolve()==WORK and OUT.resolve()==OUT
    assert not WORK.exists() and not OUT.exists()
    sample(c.c_void_p(-1))
    pins={}
    (WORK/P).mkdir(parents=True)
    for n in NAMES:
        rel=P+n+'.py'
        raw=subprocess.check_output(['git','show',REV+':'+rel])
        with (WORK/rel).open('xb') as f:
            f.write(raw)
        pins[rel]=hashlib.sha256(raw).hexdigest()
        assert sha(WORK/rel)==pins[rel]
    cmd=[sys.executable,'-I','-B',P+'synthetic.py','pilot']
    OUT.mkdir()
    save('start.json',dict(revision=REV,pins=pins,command=['python',*cmd[1:]],binary=BINARY))
    t=time.monotonic()
    readings=[]
    with (OUT/'out.txt').open('xb') as out,(OUT/'err.txt').open('xb') as err:
        p=subprocess.Popen(cmd,cwd=WORK,env={**os.environ,'TEMP':str(WORK),'TMP':str(WORK)},
                           stdout=out,stderr=err,stdin=subprocess.DEVNULL)
        handle=c.c_void_p(int(p._handle))
        try:
            while p.poll() is None:
                try:
                    x,peak=sample(handle)
                except AssertionError:
                    if p.poll() is not None:
                        break
                    raise
                readings.append([round(time.monotonic()-t,3),x,peak])
                if x>=50 or readings[-1][0]>=100 or peak>=288*2**20:
                    raise TimeoutError
                time.sleep(.05)
        finally:
            if p.poll() is None:
                p.kill()
            status=p.wait()
            final=cpu(handle)
            stats=dict(exit=status,cpu=final,wall=round(time.monotonic()-t,3),
                       sampled_peak=max((v[2] for v in readings),default=0),
                       samples=len(readings),last=readings[-3:])
            save('exit.json',stats)
            print(stats)
    assert all(sha(WORK/f)==h for f,h in pins.items()) and sha(Path(sys.executable))==BINARY


if __name__=='__main__':
    main()
