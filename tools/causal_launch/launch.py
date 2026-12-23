"""Supervised single attempt only. No implicit mode or alternate paths."""
from pathlib import Path
import hashlib
import os
import sys

HERE=Path(__file__).absolute().parent
ROOT=HERE.parents[1]
ATTEMPT=ROOT/'tmp/causal-bank-sole-attempt'
NAMES=('FSG','IT','ZL')


def main():
    if len(sys.argv)!=3 or sys.argv[1] not in ('confirmed-once','bound-worker'):
        return 1
    pin=sys.argv[2]
    if not (sys.flags.isolated and sys.dont_write_bytecode and sys.flags.no_site and
            Path.cwd()==ROOT and len(pin)==64 and not sys.flags.optimize):
        return 1
    parent=sys.argv[1]=='confirmed-once'
    if parent:
        base=ROOT/'tmp'
        if base.is_symlink() or base.is_junction():
            return 1
        ATTEMPT.mkdir()
        ticket=os.urandom(32)
        with (ATTEMPT/'started').open('xb') as f:
            f.write(hashlib.sha256(ticket).digest())
            f.flush()
            os.fsync(f.fileno())
    else:
        ticket=sys.stdin.buffer.read(33)
        if len(ticket)!=32 or hashlib.sha256(ticket).digest()!=(ATTEMPT/'started').read_bytes():
            return 1
    sys.path.insert(0,str(HERE))
    from guards import need, plain, guarded, publish, in_job
    import runtime as r
    need(plain(ATTEMPT).is_dir())
    r.validate(pin,True)
    if parent:
        cmd=[r.PY,*r.FLAGS,HERE/'launch.py','bound-worker',pin]
        answer,_=guarded(cmd,ROOT,r.env(),ticket)
        r.validate(pin,True)
        need(set(os.listdir(ATTEMPT))=={'started','consumed'})
        publish(ATTEMPT,r.output(answer,NAMES))
    else:
        need(in_job())
        (ATTEMPT/'consumed').mkdir()
        sys.path.insert(0,str(r.FROZEN))
        import adapter,transport
        need(Path(adapter.__file__)==r.FROZEN/'adapter.py')
        need(Path(transport.__file__)==r.FROZEN/'transport.py')
        buf=r.execute(adapter,transport,ROOT,r.digest(ROOT/'.git/config'))
        r.validate(pin,True)
        sys.stdout.buffer.write(buf)
        sys.stdout.buffer.flush()
    return 0


if __name__=='__main__':
    try:
        rc=main()
    except BaseException:
        rc=1
    os._exit(rc)
