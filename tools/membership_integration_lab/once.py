"""Only the new mock integration timing. Single attempt, aggregate evidence."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import sys
import threading
import time

T = time.monotonic()
LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[1]
halt = threading.Event()


class PM(ctypes.Structure):
    _fields_ = [('cb',ctypes.c_uint32),('faults',ctypes.c_uint32),
                ('peak',ctypes.c_size_t),('extra',ctypes.c_size_t*7)]


def usage():
    m = PM()
    m.cb = ctypes.sizeof(m)
    if not ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(m),m.cb):
        os._exit(75)
    cpu,wall = time.process_time(),time.monotonic()-T
    if cpu>=60 or wall>=120 or not 0<m.peak<512*2**20:
        os._exit(76)
    return dict(cpu=cpu,wall=round(wall,4),peak=m.peak)


def watch():
    while not halt.wait(.05):
        usage()


def pins():
    for f,digest in json.loads((LAB/'freeze.json').read_bytes()).items():
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==digest
    assert shutil.disk_usage(ROOT).free>=2**30


def run():
    assert sys.flags.isolated and sys.dont_write_bytecode and sys.version_info[:3]==(3,13,15)
    assert sqlite3.sqlite_version=='3.50.4' and Path.cwd()==ROOT and len(sys.argv)==1
    assert hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest()=='85b71d8c6ec1905935f74be0c9869aae198d00e98f39df699ec66f9c5a84cecd'
    pins()
    sys.path.insert(0,str(LAB))
    import fiction as F
    import join as J
    details = dict(archive_rows=22223,approved=209,shared=44,shapes=J.L.SHAPES)
    with F.area() as d:
        args = F.build(d,22223)
        assert args[2].count==22223
        details['sizes'] = {p.name:p.stat().st_size for p in d.iterdir()}
        assert sum(details['sizes'].values())<512*2**20
        details['ready'] = usage()
        result = J.receive(d,*args)
        details['received'] = usage()
        assert result==J.pack([F.tokens(i,r['words']) for i,r in enumerate(F.layout())])
        del result
    assert not d.exists()
    pins()
    details['cleanup_verified'] = True
    details['end'] = usage()
    return details


def log(name,fields):
    with (LAB/name).open('xb') as f:
        b = (json.dumps(fields,sort_keys=True,indent=2)+'\n').encode()
        if f.write(b)!=len(b):
            raise OSError
        f.flush()
        os.fsync(f.fileno())


if __name__=='__main__':
    if not __debug__:
        raise SystemExit(81)
    log('timing.start',usage())
    threading.Thread(target=watch,daemon=True).start()
    try:
        log('timing.json',run())
        print(usage())
    except BaseException:
        raise SystemExit(83) from None
    finally:
        halt.set()
