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

HERE=Path(__file__).absolute().parent
ROOT=HERE.parents[1]
LOCAL='61afaecbe7b6f69b305b25a82df9d20b74424fa0a9578dfffbaaefe50e1f368c'
PARSING={'builder':'0b4c94b638ee6b19264dbe2995a8ea7f8d0c2fd8baf199a11245203f6eb0c668',
         'parser':'9400fa662fc5b4c7ac64393cade84f4bc5dbf0b02203ef61aa4e847543ec87d1',
         'corepins':'3d35e34ad0a06376140fa27749fb8433516e240b436aa86f7959f73376f22b76'}
CORE=('producer','checker','batch','audit_batch','invented','synthetic')
LOCAL_MODULES=('limits','records','projection','gate','pipeline','entry','proof')


def hashbytes(b):
    return hashlib.sha256(b).hexdigest()


def load_source(name,src):
    assert name not in sys.modules
    m=types.ModuleType(name)
    m.__file__=name+'.py'
    sys.modules[name]=m
    exec(compile(src,m.__file__,'exec'),m.__dict__)


def fixed(p):
    assert p.is_absolute() and '..' not in p.parts
    for item in [*reversed(p.parents),p]:
        assert not item.is_symlink() and not item.is_junction()
    assert p.resolve()==p and p.stat().st_nlink==1 and p.is_file()
    return p


def check_files():
    assert Path.cwd()==ROOT and sys.version_info[:3]==(3,13,15) and sqlite3.sqlite_version=='3.50.4'
    local=fixed(HERE/'binding.local.json').read_bytes()
    assert hashbytes(local)==LOCAL
    b=json.loads(local)
    assert fixed(Path(sys.executable))==fixed(Path(b.pop('interpreter')))
    paths={k:ROOT/v for k,v in b.items()}
    # No existence check or read of the database at this point.
    for k,p in paths.items():
        assert p.is_relative_to(ROOT) and '..' not in p.parts

    for k,h in PARSING.items():
        assert hashbytes(fixed(paths[k]).read_bytes())==h
    old=json.loads(fixed(paths['corepins']).read_bytes())
    for n,h in old.items():
        assert hashbytes(fixed(ROOT/n).read_bytes())==h
    pin_bytes=fixed(HERE/'PINS.json').read_bytes()
    pins=json.loads(pin_bytes)
    src={}
    for name in (*CORE,*LOCAL_MODULES,'review_completion'):
        p=paths['schema'] if name=='review_completion' else (paths['science'] if name in CORE else HERE)/(name+'.py')
        data=fixed(p).read_bytes()
        assert hashbytes(data)==pins[name+'.py']
        if name in CORE:
            assert old[p.relative_to(ROOT).as_posix()]==pins[name+'.py']
        src[name]=data
    assert hashbytes(fixed(paths['schema']).read_bytes())=='1c1cb3fa144a11d0a92774bcb05c65ef6fcf97e37e7c922add4f8213cd8bdaca'
    return paths,src,hashbytes(pin_bytes)


def run():
    stage,=sys.argv[1:]
    paths,src,ph=check_files()
    assert stage in ('custody','produce','audit')
    for name in ('limits','records','proof','projection','review_completion','gate','pipeline'):
        load_source(name,src[name])
    if stage=='produce':
        for n in ('producer','batch'):
            load_source(n,src[n])
    if stage=='audit':
        for n in ('checker','audit_batch'):
            load_source(n,src[n])
    import limits as L, records, projection, gate, pipeline

    def approved():
        assert check_files()==(paths,src,ph)
        assert records.filehash(fixed(Path(sys.executable)))==L.PYTHON
        return gate.release(paths['review'],paths['parent'],paths['registry'],ph,stage)

    clearance=approved()
    subject=clearance[0]
    gate.reserve(paths['anchor'],paths['ledger'],stage,clearance)

    def bind():
        inventory=fixed(paths['inventory']).read_bytes()
        assert hashbytes(inventory)==L.INVENTORY
        data=records.parse(inventory)
        assert (data['record_count'],data['loci_jsonl_sha256'])==(L.COUNT,L.STREAM)
        rb=fixed(paths['roster']).read_bytes()
        wb=fixed(paths['widths']).read_bytes()
        assert (hashbytes(rb),hashbytes(wb))==(L.ROSTER,L.WIDTHS)
        return rb,wb

    def confirm():
        assert approved()==clearance
        for k,h in zip(L.STAGES,clearance[1]):
            assert fixed(paths['anchor']/k).read_bytes()==records.pack([subject,k,h])
        bind()
        return subject

    rows=projection.allowlist(*bind(),(L.ROSTER,L.WIDTHS),L.SHAPES,44,{'IT':88,'ZL':23})
    budget=pipeline.Budget(paths['ledger'],stage,T0)
    done=threading.Event()
    watcher=threading.Thread(target=budget.watch,args=(done,),daemon=True)
    watcher.start()
    try:
        result=pipeline.execute(stage,paths['ledger'],subject,rows,L.SHAPES,
                                (paths['db'],paths['archive']) if stage=='custody' else None,budget,confirm)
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
