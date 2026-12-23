"""Common local parent and child control. No command entry. Only rehearsal has a caller."""
from hashlib import sha256
import os
import sys
import json
from pathlib import Path

HERE = Path(__file__).absolute().parent
ROOT = HERE.parents[1]
KERNEL = ROOT/'tools/dispersion_pair'
HELP = ROOT/'tools/causal_launch'
CACHE = ROOT/'tmp/dispersion-r2-absent-cache'
FLAGS = ['-I','-B','-S','-X','pycache_prefix='+str(CACHE)]
CAPS = {'prior':(600,900,512*2**20),'flags':(240,330,384*2**20)}


def need(ok):
    if not ok:
        raise ValueError


def plain(p):
    for q in (p,*p.parents):
        need(not q.lstat().st_file_attributes & 1024)
    return p


def verify(stage,pin,invented):
    need(sys.version_info[:3]==(3,13,15) and sys.maxsize==2**63-1)
    need(sys.flags.isolated and not sys.flags.optimize and sys.flags.no_site and sys.dont_write_bytecode)
    need(sys.gettrace() is None and sys.getprofile() is None)
    need(sys.pycache_prefix==str(CACHE) and not os.path.lexists(CACHE))
    need(ROOT==Path.cwd() and plain(ROOT/'tmp').is_dir())
    base = plain(Path(sys.executable)).parent
    need(base==Path(sys.base_prefix) and not (base/'python313.zip').exists() and not list(base.glob('*._pth')))
    tag = 'invented' if invented else 'owner'
    raw = plain(HERE/(stage+'.'+tag+'.json')).read_bytes()
    need(sha256(raw).hexdigest()==pin)
    doc = json.loads(raw)
    need(doc['stage']==stage and doc['scope']==tag)
    for rel,digest in doc['files'].items():
        need(sha256(plain(ROOT/rel).read_bytes()).hexdigest()==digest)
    return doc


def job(stage,pin,child,invented):
    need(__debug__ and type(child) is bool and type(invented) is bool and stage in CAPS)
    # The only current caller is synthetic and has no owner command. An owner
    # build would have to freeze its own distinct fixed entry and authorization.
    if not invented:
        import binding
        binding.authorize(ROOT,pin,stage)
    path = ROOT/'tmp'/('dispersion-r2-'+('invented-' if invented else 'owner-')+stage)
    need(ROOT==Path.cwd() and plain(ROOT/'tmp').is_dir())
    if not child:
        path.mkdir()
        ticket = os.urandom(32)
        with (plain(path)/'started').open('xb') as f:
            need(f.write(sha256(ticket).digest())==32)
            f.flush()
            os.fsync(f.fileno())
    else:
        ticket = sys.stdin.buffer.read(33)
        need(len(ticket)==32 and sha256(ticket).digest()==plain(path/'started').read_bytes())
        (path/'consumed').mkdir()
    doc = verify(stage,pin,invented)
    sys.path.extend(map(str,(KERNEL,HELP)))
    import guards,runtime,output,framing
    def check():
        need(verify(stage,pin,invented)==doc and runtime.ROOT==ROOT and runtime.inventory()==doc['runtime'])
        for mod in tuple(sys.modules.values()):
            f = getattr(mod,'__file__',None)
            if f and Path(f).is_absolute() and Path(f).is_relative_to(ROOT):
                need(Path(f).relative_to(ROOT).as_posix() in doc['files'])
        if not invented:
            runtime.repo_guard(ROOT,doc['config'])
        if stage=='prior':
            need(not set(sys.modules).intersection({'pair','producer','auditor','flagsonly'}))
    check()
    if invented:
        import fixtures
        limits = {k:(m,fixtures.SCALE[k][2]) for k,m in [('ZL',16),('IT',26)]}
    else:
        limits = binding.LIMITS
    if child:
        need(guards.in_job())
        if stage=='prior':
            import prior as worker
        else:
            import flagsonly as worker
        check()
        if invented:
            items,spec,sizes,reference = fixtures.make(True,opaque=stage=='prior')
            refs,read,calls = fixtures.transport(items,True)
            payload = worker.run(read,refs,spec,sizes,fixtures.DENY,reference,limits)
            need(len(calls)==6 and fixtures.SECRET.encode() not in payload)
        else:
            payload = binding.work(ROOT,pin,stage,doc,guards,runtime,worker.run)
        check()
        output.validate(payload,stage,limits)
        need(sys.stdout.buffer.write(payload)==len(payload))
        sys.stdout.buffer.flush()
    else:
        script = HERE/('rehearse.py' if invented else 'owner.py')
        cmd = [sys.executable,*FLAGS,script,'child',stage,pin] if invented else [sys.executable,*FLAGS,script,'child']
        data,stats = guards.guarded(cmd,ROOT,runtime.env(),ticket,*CAPS[stage])
        need(set(plain(path).iterdir())=={path/'started',path/'consumed'})
        check()
        guards.publish(path,output.validate(data,stage,limits))
        if invented:
            print('synthetic',stage,stats,len(data),sha256(data).hexdigest(),flush=True)
