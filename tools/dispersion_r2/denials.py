"""Independent terminal-path checks on disposable synthetic aggregates only."""
import os,sys,tempfile
from pathlib import Path

ROOT = Path(__file__).absolute().parents[2]
sys.path[:0] = [str(ROOT/'tools'/d) for d in ('causal_launch','dispersion_pair','dispersion_r2')]
import guards,output


def refuse(fn,*args):
    try:
        fn(*args)
    except (OSError,ValueError):
        return
    raise AssertionError


def check():
    with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as tmp:
        d = Path(tmp)
        good = output.canonical(dict(ZL=dict(reject_common=False,reject_wide=False),
                 IT=dict(reject_common=True,reject_wide=True),
                 shared=dict(reject_common=False,reject_wide=False)))
        limits = dict(ZL=(16,'gap'),IT=(26,'overlap'))
        def guarded(script):
            cmd = [sys.executable,'-I','-B','-S','-c',
                   'import sys,time;assert len(sys.stdin.buffer.read(33))==32;'+script]
            return guards.guarded(cmd,d,dict(SystemRoot=os.environ['SystemRoot']),
                                  bytes(32),2,3,128*2**20)[0]
        for bad in ('sys.exit(1)','sys.stderr.write("failure")','sys.stdout.write("x"*16385)',
                    'time.sleep(5)'):
            refuse(guarded,bad)
        raw = guarded('sys.stdout.buffer.write('+repr(good)+')')
        assert output.validate(raw,'flags',limits)==good
        refuse(output.validate,raw+b' ', 'flags',limits)
        a,b = d/'used',d/'bad'
        a.mkdir()
        b.mkdir()
        refuse(a.mkdir)
        refuse(guards.publish,b,raw,lambda f,v:f.write(v[:-1]))
        assert not (b/'aggregate.json').exists()
        guards.publish(a,raw)
        refuse(guards.publish,a,b'attempted replacement')
        assert (a/'aggregate.json').read_bytes()==good
        print('exit, stderr, overflow, timeout, invalid frame, duplicate, partial write, replacement refused')


if __name__=='__main__':
    assert __debug__
    check()
