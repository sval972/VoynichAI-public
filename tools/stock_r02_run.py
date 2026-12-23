"""Serial panel transactions. SQLite commits evidence before publishing any result."""
from contextlib import contextmanager
from math import ceil
from pathlib import Path
import gzip
import json
import multiprocessing as mp
import os
import sqlite3
from time import monotonic
from uuid import uuid4

from tools.stock_r02_proof import binding,canonical,digest,strict
from tools.three_stock_bounds import fit,product_lower
from tools.check_three_stock import alternate

LIMITS=dict(panel_seconds=900,total_seconds=5400,memory_mb=1024,file_bytes=40*1024**2,
            output_bytes=300*1024**2)


def safe(counts):
    ws=sorted(counts)
    return dict(words=ws,counts=[counts[w] for w in ws],stocks=[ws,[""],[""]],cuts=[[w,"",""] for w in ws],
                upper=len(ws),lower={e:product_lower(len(ws)-e) for e in {0,1,ceil(.02*len(ws))}},prices={})


def encode(c,name,counts,capped):
    c["binding"]=binding(name,counts)
    c["alternative"]=None if capped else alternate(c)
    # Normalize integer drop keys to the reviewed on-disk JSON schema.
    obj=json.loads(json.dumps(c))
    assert strict(obj,name,counts)
    return gzip.compress(canonical(obj),mtime=0)


def memory_mb(pid):
    # PeakWorkingSetSize from Windows PROCESS_MEMORY_COUNTERS (native layout).
    import ctypes as ct
    from ctypes import wintypes as wt
    class Memory(ct.Structure):
        _fields_=[("cb",wt.DWORD),("faults",wt.DWORD),("peak",ct.c_size_t),
                  ("other",ct.c_size_t*7)]
    k=ct.WinDLL("kernel32",use_last_error=True)
    p=ct.WinDLL("psapi",use_last_error=True)
    k.OpenProcess.restype=wt.HANDLE
    handle=k.OpenProcess(0x410,False,pid)
    if not handle:
        raise OSError(ct.get_last_error(),"OpenProcess")
    try:
        info=Memory()
        if not p.GetProcessMemoryInfo(wt.HANDLE(handle),ct.byref(info),ct.sizeof(info)):
            raise OSError(ct.get_last_error(),"GetProcessMemoryInfo")
        return info.peak/1024**2
    finally:
        k.CloseHandle(wt.HANDLE(handle))


def worker(path,status,name,counts,limits,search):
    raw=encode(search(counts),name,counts,False)
    peak=memory_mb(os.getpid())
    if len(raw)<=limits["file_bytes"]:
        path.write_bytes(raw)
    status.write_text(json.dumps(dict(bytes=len(raw),sha256=digest(raw),peak_mb=peak)))


def ledger(path):
    db=sqlite3.connect(path)
    db.row_factory=sqlite3.Row
    db.execute("PRAGMA synchronous=FULL")
    db.execute("""CREATE TABLE IF NOT EXISTS attempts(
        token TEXT PRIMARY KEY,panel TEXT,identity TEXT,state TEXT,reserved REAL,charged REAL,
        peak REAL,cause TEXT,cap INTEGER,exitcode INTEGER,certificate_sha256 TEXT,
        certificate BLOB,release TEXT)""")
    return db


@contextmanager
def serial(path):
    import msvcrt
    with path.open("a+b") as f:
        if f.tell()==0:f.write(b"1");f.flush()
        f.seek(0)
        msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        try:yield
        finally:
            f.seek(0)
            msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)


def load_done(db,name,counts,release):
    rows=db.execute("SELECT * FROM attempts WHERE panel=? AND state='done'",(name,)).fetchall()
    if not rows:return None
    assert len(rows)==1
    row=rows[0]
    assert row["release"]==release and row["identity"]==canonical(binding(name,counts)).decode()
    assert digest(row["certificate"])==row["certificate_sha256"]
    obj=json.loads(gzip.decompress(row["certificate"]))
    assert strict(obj,name,counts)
    return obj


def reconcile(db,release):
    assert not db.execute("SELECT 1 FROM attempts WHERE release!=?",(release,)).fetchone()
    # An abrupt loss without a durably witnessed outcome cannot be called a
    # cap or a software success. Charge the whole reservation and hold.
    with db:
        db.execute("""UPDATE attempts SET charged=reserved,state='fault',
                   cause='unreconciled interruption',cap=0 WHERE state='running'""")
    if db.execute("SELECT 1 FROM attempts WHERE state='fault'").fetchone():
        raise RuntimeError("Fault or uncertain exit in ledger; scoring is held")
    for r in db.execute("SELECT certificate,certificate_sha256 FROM attempts WHERE state='done'"):
        assert digest(r[0])==r[1]


def finish_cap(db,row,name,counts,release,limits):
    assert row["state"]=="capped" and row["cap"]==1 and row["release"]==release
    assert row["identity"]==canonical(binding(name,counts)).decode()
    raw=encode(safe(counts),name,counts,True)
    used=db.execute("SELECT coalesce(sum(length(certificate)),0) FROM attempts").fetchone()[0]
    if len(raw)>limits["file_bytes"] or used+len(raw)>limits["output_bytes"]:
        raise RuntimeError("Insufficient certificate storage even for the safe result")
    with db:
        db.execute("UPDATE attempts SET state='done',certificate_sha256=?,certificate=? WHERE token=?",
                   (digest(raw),raw,row["token"]))
    return load_done(db,name,counts,release)


def panel(db,folder,name,counts,release,limits=LIMITS,search=fit):
    reconcile(db,release)
    existing=load_done(db,name,counts,release)
    if existing is not None:return existing
    prior_cap=db.execute("SELECT * FROM attempts WHERE panel=? AND state='capped'",(name,)).fetchone()
    if prior_cap:return finish_cap(db,prior_cap,name,counts,release,limits)
    total,prior=db.execute("SELECT coalesce(sum(charged),0),coalesce(sum(CASE WHEN panel=? THEN charged ELSE 0 END),0) FROM attempts",(name,)).fetchone()
    reserve=max(0,min(limits["panel_seconds"]-prior,limits["total_seconds"]-total))
    token=uuid4().hex
    with db:
        db.execute("""INSERT INTO attempts(token,panel,identity,state,reserved,charged,release)
                   VALUES(?,?,?,'running',?,?,?)""",
                   (token,name,canonical(binding(name,counts)).decode(),reserve,reserve,release))
    candidate=folder/(token+".candidate")
    status=folder/(token+".status")
    start=monotonic()
    proc=None
    peak=0
    cause=None
    try:
        disk=sum(p.stat().st_size for p in folder.iterdir() if p.is_file())
        if reserve<=0:
            cause="cumulative time"
        elif disk+3*limits["file_bytes"]+1024**2>limits["output_bytes"]:
            cause="insufficient reserved output space"
        else:
            proc=mp.Process(target=worker,args=(candidate,status,name,counts,limits,search))
            proc.start()
            while proc.is_alive():
                proc.join(min(.10,max(0,reserve-(monotonic()-start))))
                if proc.is_alive():
                    if monotonic()-start>=reserve:
                        cause="time"
                    else:
                        try:peak=max(peak,memory_mb(proc.pid)+memory_mb(os.getpid()))
                        except OSError:
                            proc.join(.01)
                            if proc.is_alive():raise
                        if peak>=limits["memory_mb"]:cause="memory"
                    if cause:
                        proc.terminate();proc.join()
                        break
            if not cause:
                if proc.exitcode!=0:raise RuntimeError(f"Search failed with exit {proc.exitcode}")
                meta=json.loads(status.read_bytes())
                peak=max(peak,meta["peak_mb"]+memory_mb(os.getpid()))
                if meta["bytes"]>limits["file_bytes"]:cause="file bytes"
                elif peak>=limits["memory_mb"]:cause="memory"
                elif monotonic()-start>=reserve:cause="time"
                else:
                    raw=candidate.read_bytes()
                    assert len(raw)==meta["bytes"] and digest(raw)==meta["sha256"]
                    assert strict(json.loads(gzip.decompress(raw)),name,counts)
                    used=db.execute("SELECT coalesce(sum(length(certificate)),0) FROM attempts").fetchone()[0]
                    if used+len(raw)>limits["output_bytes"]:cause="total certificate bytes"
        if cause:
            with db:
                db.execute("UPDATE attempts SET state='capped',charged=?,peak=?,cause=?,cap=1,exitcode=? WHERE token=?",
                           (monotonic()-start,peak,cause,proc.exitcode if proc else None,token))
            row=db.execute("SELECT * FROM attempts WHERE token=?",(token,)).fetchone()
            return finish_cap(db,row,name,counts,release,limits)
        used=db.execute("SELECT coalesce(sum(length(certificate)),0) FROM attempts").fetchone()[0]
        if len(raw)>limits["file_bytes"] or used+len(raw)>limits["output_bytes"]:
            raise RuntimeError("Insufficient certificate storage even for the safe result")
        elapsed=monotonic()-start
        with db:
            db.execute("""UPDATE attempts SET state='done',charged=?,peak=?,cause=?,cap=?,exitcode=?,
                      certificate_sha256=?,certificate=? WHERE token=?""",
                       (elapsed,peak,cause or "normal",int(bool(cause)),proc.exitcode if proc else None,
                        digest(raw),raw,token))
    except BaseException as err:
        if proc is not None and proc.is_alive():
            proc.terminate();proc.join()
        # A controlled operator interrupt permits a future retry with its
        # measured time debited. All other faults are terminal pending review.
        interrupted=isinstance(err,KeyboardInterrupt)
        with db:
            db.execute("""UPDATE attempts SET state=?,charged=?,peak=?,cause=?,cap=0,exitcode=? WHERE token=?
                      AND state='running'""",("interrupted" if interrupted else "fault",monotonic()-start,peak,
                        repr(err),proc.exitcode if proc else None,token))
        raise
    finally:
        candidate.unlink(missing_ok=True)
        status.unlink(missing_ok=True)
    return load_done(db,name,counts,release)
