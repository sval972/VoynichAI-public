"""Private artificial lab. No CLI paths, publication, grant, or production entry."""
from pathlib import Path
import json
import sqlite3
import sys

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[1]
sys.path[:0] = [str(ROOT/'tools/fixed_string_run'),str(ROOT/'tools/row_membership_lab')]
import projection as P
import limits as L
from records import filehash, need, pack, regular, sha
import proof

# Synthetic constants in this process only. No change to the reviewed files.
L.VERSION = {'IT': ('EvaT','a'*64), 'ZL': ('Eva-','b'*64)}
SOURCES = {k:(digest,alphabet,'2.0') for k,(alphabet,digest) in L.VERSION.items()}
DDL = ('CREATE TABLE loci (source_id TEXT, locus_id TEXT, transcriber TEXT NOT NULL, '
       'page TEXT, folio_group TEXT, split TEXT, alphabet TEXT, locus_type TEXT, '
       'eligible INTEGER, record_json TEXT, PRIMARY KEY (source_id, locus_id, transcriber))')
BOTH = P.Q.replace('SELECT\n','SELECT record_json,\n',1)


def identity(f):
    regular(f)
    s = f.stat()
    return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns


def guards(folder):
    need(folder.parent == LAB and folder.name.startswith('mock_') and folder.resolve()==folder)
    need(not folder.is_symlink() and not folder.is_junction())
    need({x.name for x in folder.iterdir()} == {'toy.db','toy.stream'})
    db, arc = folder/'toy.db',folder/'toy.stream'
    return identity(db),identity(arc),filehash(db)


def pieces(arc):
    with arc.open('rb') as stream:
        while b := stream.read(65521):
            yield b


def headers(db,allow):
    db.execute('PRAGMA query_only=ON')
    db.execute('PRAGMA trusted_schema=OFF')
    db.execute('PRAGMA temp_store=MEMORY')
    db.execute('BEGIN')
    need(db.in_transaction and db.execute('pragma query_only').fetchone()==(1,))
    need(db.execute('pragma trusted_schema').fetchone()==(0,))
    need(db.execute("select type,sql from sqlite_master where name='loci'").fetchall()==[('table',DDL)])
    cols = list(db.execute('pragma index_xinfo('+P.INDEX+')'))
    need([(r[2],r[3],r[4]) for r in cols if r[5]] ==
         [(k,0,'BINARY') for k in ('source_id','locus_id','transcriber')])
    for cmd in (P.META,P.RAW,BOTH):
        plan, = db.execute('EXPLAIN QUERY PLAN '+cmd,(None,None)).fetchall()
        need('SEARCH loci USING' in plan[3] and P.INDEX in plan[3]
             and '(source_id=? AND locus_id=?)' in plan[3])
    out = []
    for r in allow:
        key = r['witness'],r['locator']
        meta, = db.execute(P.META,key).fetchall()
        need(type(meta[0]) is str and meta[1:5] == (r['page'],r['group'],r['split'],L.VERSION[key[0]][0]))
        need(meta[5] in ('P0','P1') and type(meta[6]) is int and meta[6]==1)
        out.append((key,meta))
    return tuple(out)


def receive(folder, bundle, db_pin, archive_pin):
    # No writable handles, callbacks, per-row diagnostics or partial results.
    try:
        before = guards(folder)
        need(before[2]==db_pin and type(archive_pin) is proof.Commitment)
        digest = archive_pin.digest
        count = archive_pin.count
        rb,wb,pins,checks = bundle
        allow = P.allowlist(rb,wb,pins,L.SHAPES,44,checks)
        need(len(allow)==209 and len({r['locator'] for r in allow})==165)
        approved = tuple((r['witness'],r['locator'],r['page'],r['group'],r['split']) for r in allow)
        need(all(r[1].startswith('toy') for r in approved))
        uri = (folder/'toy.db').as_uri()+'?mode=ro'
        db = sqlite3.connect(uri,uri=True,isolation_level=None,timeout=0)
        try:
            meta = headers(db,allow)
            # All metadata checks precede materialization. Strings and enclosing tuples are immutable.
            def candidate(key,m):
                (text,), = db.execute(P.RAW,key).fetchall()
                need(type(text) is str)
                return (*key,m[0],text)
            selected = tuple(candidate(k,m) for k,m in meta)
            need(proof.check(proof.Commitment(digest,count), approved,SOURCES,selected,
                             pieces(folder/'toy.stream')))
            result = []
            for r,(key,m),record in zip(allow,meta,selected,strict=True):
                (same,*fields), = db.execute(BOTH,key).fetchall()
                need(type(same) is str and same.encode()==record[3].encode())
                first = tuple(P.first(record[3],m,r))
                second = tuple(P.independent(fields,m,r))
                need(first==second)
                result.append(first)
            need(db.in_transaction and not db.total_changes)
            db.execute('COMMIT')
        finally:
            db.close()
        need(guards(folder)==before)
        return pack(result)
    except Exception:
        return None
