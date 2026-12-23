"""Guarded synthetic pair only. No command or code path for historic input."""
import sys
import os
import json
from pathlib import Path
from hashlib import sha256

HERE = Path(__file__).absolute().parent
ROOT = HERE.parents[1]
HELP = ROOT/'tools/causal_launch'
ATTEMPT = ROOT/'tmp/dispersion-pair-invented-v1'
CACHE = ROOT/'tmp/dispersion-pair-no-cache'
FLAGS = ['-I','-B','-S','-X','pycache_prefix='+str(CACHE)]


def need(ok):
    if not ok:
        raise ValueError


def plain(p):
    for item in (p,*p.parents):
        need(not item.lstat().st_file_attributes & 1024)
    return p


def validate(pin):
    need(ROOT==Path.cwd() and plain(ROOT/'tmp').is_dir())
    need(sys.flags.isolated and not sys.flags.optimize and sys.flags.no_site and sys.dont_write_bytecode)
    need(sys.gettrace() is None and sys.getprofile() is None)
    need(sys.pycache_prefix==str(CACHE) and not os.path.lexists(CACHE))
    need(sys.version_info[:3]==(3,13,15) and sys.maxsize==2**63-1)
    base = plain(Path(sys.executable)).parent
    need(base==Path(sys.base_prefix) and not (base/'python313.zip').exists() and not list(base.glob('*._pth')))
    raw = plain(HERE/'pins.json').read_bytes()
    need(sha256(raw).hexdigest()==pin)
    doc = json.loads(raw)
    need(doc['scope']=='invented only')
    for rel,digest in doc['files'].items():
        need(sha256(plain(ROOT/rel).read_bytes()).hexdigest()==digest)
    return doc


def main():
    _,mode,pin = sys.argv
    need(mode in ('invented','child') and ROOT==Path.cwd() and plain(ROOT/'tmp').is_dir())
    if mode=='invented':
        ATTEMPT.mkdir()
        ticket = os.urandom(32)
        with (plain(ATTEMPT)/'started').open('xb') as f:
            need(f.write(sha256(ticket).digest())==32)
            f.flush()
            os.fsync(f.fileno())
    else:
        ticket = sys.stdin.buffer.read(33)
        need(len(ticket)==32 and sha256(ticket).digest()==plain(ATTEMPT/'started').read_bytes())
        (ATTEMPT/'consumed').mkdir()
    doc = validate(pin)
    sys.path.extend(map(str,(HERE,HELP)))
    import guards,runtime,pair,producer,auditor,framing,fixtures
    for mod in (guards,runtime,pair,producer,auditor,framing,fixtures):
        need(Path(mod.__file__).relative_to(ROOT).as_posix() in doc['files'])
    need(runtime.inventory()==doc['runtime'])
    limits = {'IT':(26,'overlap'),'ZL':(16,'overlap')}  # invented layouts
    if mode=='child':
        need(guards.in_job())
        data = pair.release(fixtures.play(True),limits)
        need(validate(pin)==doc)
        need(sys.stdout.buffer.write(data)==len(data))
        sys.stdout.buffer.flush()
    else:
        payload,stats = guards.guarded([sys.executable,*FLAGS,HERE/'rehearse.py','child',pin],
            ROOT,runtime.env(),ticket,cpu=240,elapsed=330,memory=384*2**20)
        need(set(os.listdir(plain(ATTEMPT)))=={'started','consumed'})
        need(validate(pin)==doc and runtime.inventory()==doc['runtime'])
        guards.publish(ATTEMPT,pair.release(payload,limits))
        print('synthetic cost only',stats,flush=True)


if __name__=='__main__':
    try:
        main()
    except BaseException:
        os._exit(1)
    os._exit(0)
