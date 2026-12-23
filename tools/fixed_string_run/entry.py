"""One isolated process per authorized stage. No development or fixture switch."""
import sys
if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.optimize):
    raise SystemExit(81)
import time
T0=time.monotonic()
import hashlib
import json
import sqlite3
import threading
import types
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
LOCAL='2e4287cb56aee4efc9ddacc68234c5fdda85a561ebf6bed862c1f6fed981e105'
PARSING={'builder':'0b4c94b638ee6b19264dbe2995a8ea7f8d0c2fd8baf199a11245203f6eb0c668',
         'parser':'9400fa662fc5b4c7ac64393cade84f4bc5dbf0b02203ef61aa4e847543ec87d1',
         'corepins':'3d35e34ad0a06376140fa27749fb8433516e240b436aa86f7959f73376f22b76'}
CORE=('producer','checker','batch','audit_batch','invented','synthetic')
LOCAL_MODULES=('limits','records','projection','gate','pipeline','entry','rehearse')


def hashbytes(b):
    return hashlib.sha256(b).hexdigest()


def load_source(name,src):
    assert name not in sys.modules
    m=types.ModuleType(name)
    m.__file__=name+'.py'
    sys.modules[name]=m
    exec(compile(src,m.__file__,'exec'),m.__dict__)


def check_files():
    assert Path.cwd()==ROOT and sys.version_info[:3]==(3,13,15) and sqlite3.sqlite_version=='3.50.4'
    local=(HERE/'binding.local.json').read_bytes()
    assert hashbytes(local)==LOCAL
    b=json.loads(local)
    assert Path(sys.executable).resolve()==Path(b.pop('interpreter')).resolve()
    paths={k:ROOT/v for k,v in b.items()}
    # No existence check or read of the database at this point.
    for k,p in paths.items():
        assert p.is_relative_to(ROOT) and '..' not in p.parts
        if k!='db':
            assert p.resolve()==p
    for k,h in PARSING.items():
        assert hashbytes(paths[k].read_bytes())==h
    old=json.loads(paths['corepins'].read_bytes())
    for n,h in old.items():
        assert hashbytes((ROOT/n).read_bytes())==h
    pin_bytes=(HERE/'PINS.json').read_bytes()
    pins=json.loads(pin_bytes)
    src={}
    for name in (*CORE,*LOCAL_MODULES,'review_completion'):
        p=paths['schema'] if name=='review_completion' else (paths['science'] if name in CORE else HERE)/(name+'.py')
        data=p.read_bytes()
        assert hashbytes(data)==pins[name+'.py']
        if name in CORE:
            assert old[p.relative_to(ROOT).as_posix()]==pins[name+'.py']
        src[name]=data
    assert hashbytes(paths['schema'].read_bytes())=='1c1cb3fa144a11d0a92774bcb05c65ef6fcf97e37e7c922add4f8213cd8bdaca'
    return paths,src,hashbytes(pin_bytes)


def run():
    stage,=sys.argv[1:]
    paths,src,ph=check_files()
    assert stage in ('custody','produce','audit')
    for name in ('limits','records','projection','review_completion','gate','pipeline'):
        load_source(name,src[name])
    if stage=='produce':
        for n in ('producer','batch'):
            load_source(n,src[n])
    if stage=='audit':
        for n in ('checker','audit_batch'):
            load_source(n,src[n])
    import limits as L, records, projection, gate, pipeline

    def confirm():
        assert check_files()==(paths,src,ph)
        assert records.filehash(Path(sys.executable))==L.PYTHON
        assert records.filehash(paths['roster'])==L.ROSTER and records.filehash(paths['widths'])==L.WIDTHS
        return gate.release(paths['review'],paths['registry'],ph)

    subject=confirm()
    rows=projection.allowlist(paths['roster'].read_bytes(),paths['widths'].read_bytes(),
                              (L.ROSTER,L.WIDTHS),L.SHAPES,44,{'IT':88,'ZL':23})
    gate.reserve(paths['anchor'],paths['ledger'],stage,subject)
    budget=pipeline.Budget(paths['ledger'],stage,T0)
    done=threading.Event()
    watcher=threading.Thread(target=budget.watch,args=(done,),daemon=True)
    watcher.start()
    try:
        result=pipeline.execute(stage,paths['ledger'],subject,rows,L.SHAPES,
                                paths['db'] if stage=='custody' else None,budget,confirm)
        budget.check(True)
    finally:
        done.set()
        watcher.join()
    print(records.pack(result).decode(),end='')


if __name__=='__main__':
    try:
        run()
    except BaseException:
        print('STOP. Preserve state. No retries.',file=sys.stderr)
        raise SystemExit(83)
