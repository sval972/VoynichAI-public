"""Supplementary synthetic denial tests. Never touches the rehearsal directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import os

base = Path(__file__).absolute().parents[2]
sys.path.insert(0,str(base/'tools/causal_launch'))
import guards


def denied(f,*args):
    try:
        f(*args)
    except (OSError,ValueError,RuntimeError):
        return
    raise AssertionError('unexpected success')


def main():
    assert __debug__
    with TemporaryDirectory(dir=base/'tmp') as d:
        root = Path(d)
        a = root/'attempt'
        a.mkdir()
        denied(a.mkdir)
        denied(guards.publish,a,b'abcdef',lambda f,v:f.write(v[:-1]))
        assert not (a/'aggregate.json').exists()
        b = root/'sealed'
        b.mkdir()
        guards.publish(b,b'original')
        denied(guards.publish,b,b'replace')
        assert (b/'aggregate.json').read_bytes()==b'original'
        for body in ("sys.stderr.write('fault')","sys.exit(2)",
                     "sys.stdout.write('A'*16385)", "import time;time.sleep(3)"):
            cmd = [sys.executable,'-I','-B','-S','-c',
                   'import sys;assert len(sys.stdin.buffer.read(33))==32;'+body]
            denied(guards.guarded,cmd,root,{'SystemRoot':os.environ['SystemRoot']},
                   bytes(32),3,1,128*2**20)
        print('duplicate, short write, replacement, stderr, exit, oversized and timeout refused')


if __name__=='__main__':
    main()
