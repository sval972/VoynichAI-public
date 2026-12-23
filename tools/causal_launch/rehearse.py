"""Inventions only. This script never imports launch.py or runs in a research repository."""
from pathlib import Path
import hashlib
import json
import os
import subprocess as sp
import sys
import tempfile
import time
import uuid

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from guards import guarded, in_job, need, plain, publish
import runtime as rt

MOCK=rt.ROOT/'tmp'/'invented-bank-guard'
NAMES=['A','B','C']


def fixture(repo, change):
    sys.path.insert(0,str(rt.FROZEN))
    from test_invented import raw
    plain(repo)
    need(repo.parent.parent==MOCK and not (repo/'.git').exists())
    env=dict(rt.env(),GIT_CEILING_DIRECTORIES=str(repo.parent),GIT_AUTHOR_NAME='Toy',
             GIT_AUTHOR_EMAIL='toy@example.invalid',GIT_COMMITTER_NAME='Toy',
             GIT_COMMITTER_EMAIL='toy@example.invalid',GIT_AUTHOR_DATE='2001-01-01T00:00:00Z',
             GIT_COMMITTER_DATE='2001-01-01T00:00:00Z')
    def git(*args):
        if args[0]!='init':
            need(plain(repo/'.git').is_dir())
        p=sp.run([rt.GIT,'--no-replace-objects','--no-lazy-fetch',*args],cwd=repo,
                 env=env,capture_output=True,timeout=8,stdin=sp.DEVNULL)
        need(not p.returncode and not p.stderr)
        return p.stdout.decode('ascii').strip()
    git('init','--quiet','--template=','--object-format=sha1')
    for folder in ['src','tools','experiments']:
        (repo/folder).mkdir()
        (repo/folder/('E2338_PAGE_DONOR_BANK.md' if folder=='experiments' else 'toy')).write_bytes(b'invented')
    git('add','--','src','tools','experiments')
    git('commit','-qm','toy base')
    parent=git('rev-parse','HEAD')
    code=[git('rev-parse','HEAD:'+k) for k in ('src','tools','experiments/E2338_PAGE_DONOR_BANK.md')]
    target=repo/'results/E2338'
    target.mkdir(parents=True)
    ids=[]
    for i,name in enumerate(NAMES):
        b=raw(i,change if i==2 else '')
        oid=hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
        for role in ('producer','auditor'):
            (target/(role+'_'+name+'.json.gz')).write_bytes(b)
        ids.append(oid)
    git('add','--','results')
    git('commit','-qm','toy result')
    if change=='wrong-id':
        ids[-1]='1'*40
    spec=dict(parent=parent,code=code,ids=ids,close=git('rev-parse','HEAD'),
              tree=git('rev-parse','HEAD^{tree}'),config=rt.digest(repo/'.git/config'))
    (repo/'mock.json').write_bytes(rt.canonical(spec))


def child(repo, mode, pin):
    need(sys.stdin.buffer.read(33)==b'invented-only' and in_job())
    need(plain(repo).parent.parent==MOCK and repo.name=='repo')
    if mode=='stderr':
        sys.stderr.write('artificial diagnostic')
    elif mode=='crash':
        raise ValueError('toy exception')
    elif mode=='excess':
        sys.stdout.buffer.write(b'x'*17000)
    elif mode=='partial':
        sys.stdout.buffer.write(b'{"A":')
    elif mode in ('cpu','memory','wall'):
        cmd={'cpu':'import time\nt=time.monotonic()\nwhile time.monotonic()-t<4: pass',
             'memory':'try: b=bytearray(96*1024**2)\nexcept MemoryError: exitcode=72\nelse: exitcode=0\nraise SystemExit(exitcode)',
             'wall':'import time; time.sleep(5)'}[mode]
        p=sp.run([rt.PY,*rt.FLAGS,'-c',cmd],env=rt.env(),capture_output=True)
        if mode=='memory' and p.returncode==72 and not p.stderr:
            sys.stdout.buffer.write(b'caught-memory-limit')
        else:
            sys.stdout.buffer.write(b'LIMIT MISSED')
    else:
        rt.validate(pin,False)
        sys.path.insert(0,str(rt.FROZEN))
        import adapter as a,transport as t
        data=json.loads((repo/'mock.json').read_bytes())
        need(set(data['ids']).isdisjoint(p[2] for p in a.PANELS))
        need(data['close']!=a.CLOSE and data['parent']!=a.PARENT)
        for mod in (a,t):
            mod.CLOSE,mod.PARENT=data['close'],data['parent']
            mod.PANELS=tuple((k,k,oid,(12,84,840,300,1000,1000)) for k,oid in zip(NAMES,data['ids']))
        a.CODE,a.ROOT=tuple(data['code']),data['tree']
        answer=rt.execute(a,t,repo,data['config'])
        rt.validate(pin,False)
        sys.stdout.buffer.write(answer)
    sys.stdout.buffer.flush()
    sys.stderr.flush()


def run():
    need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site)
    pin=rt.digest(HERE/'pins.json')
    rt.validate(pin,False)
    MOCK.mkdir(exist_ok=True)
    plain(MOCK)
    with tempfile.TemporaryDirectory(dir=MOCK) as base:
        base=Path(base)
        repo=base/'repo'
        repo.mkdir()
        mode=sys.argv[1]
        need(mode in ('ok','axis','wrong-id','guard'))
        if mode!='guard':
            fixture(repo,mode)
        def one(dest,which,**limits):
            dest.mkdir()
            cmd=[rt.PY,*rt.FLAGS,HERE/'rehearse.py','child',repo,which,pin]
            buf,cost=guarded(cmd,rt.ROOT,rt.env(),b'invented-only',**limits)
            if which=='memory':
                assert buf==b'caught-memory-limit'
                raise MemoryError
            if which in ('cpu','wall','stderr','excess','crash'):
                raise AssertionError
            value=rt.output(buf,NAMES)
            publish(dest,value)
            return cost
        if mode=='ok':
            dest=base/'success'
            cost=one(dest,mode)
            before=(dest/'aggregate.json').read_bytes()
            need(all(v['full']=='1/2' and v['robust']=='permits' for v in json.loads(before).values()))
            try:
                one(dest,mode)
            except FileExistsError:
                pass
            else:
                raise AssertionError
            need(before==(dest/'aggregate.json').read_bytes())
            print('PASS chain, exact halves, duplicate refused; job cpu, wall, peak, processes',cost)
            return
        cases=['partial','excess','stderr','crash','cpu','memory','wall'] if mode=='guard' else [mode]
        for case in cases:
            dest=base/case
            limits={'cpu':dict(cpu=.4),'memory':dict(memory=64*2**20),'wall':dict(elapsed=1.5)}
            start=time.monotonic()
            try:
                one(dest,case,**limits.get(case,{}))
            except (ValueError,OSError,MemoryError) as exc:
                duration=time.monotonic()-start
                if case=='memory': assert type(exc) is MemoryError
                if case=='cpu': assert .25<duration<3.5
                if case=='wall': assert 1.45<=duration<4
                need(dest.is_dir() and not (dest/'aggregate.json').exists())
            else:
                raise AssertionError
            print('refused',case,round(duration,3))
        if mode=='guard':
            dest=base/'torn'
            dest.mkdir()
            try:
                publish(dest,b'{}',lambda s,b:s.write(b[:1]))
            except ValueError:
                need(not (dest/'aggregate.json').exists())
            else:
                raise AssertionError
            print('refused torn staging')


if __name__=='__main__':
    if sys.argv[1:2]==['child']:
        try:
            child(Path(sys.argv[2]),sys.argv[3],sys.argv[4])
        except BaseException:
            os._exit(1)
        os._exit(0)
    run()
