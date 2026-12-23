"""Standalone synthetic checks. No caller-supplied paths or source objects."""
from contextlib import redirect_stdout, redirect_stderr
from dataclasses import replace
from io import StringIO
from itertools import product, permutations
import json
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import locality_guard as guard
from locality_layout_inventions import Row, backwards


def reference(seq):
    # Simulate source order, including disqualifiers that the upper guard ignores.
    active, denied = [], set()
    for r, quality in seq:
        if r.kind not in ("P0", "P1") or not quality:
            active.clear()
            continue
        if r.start or (active and active[-1]+1 != r.number):
            active.clear()
        active.append(r.number)
        if len(active) >= 4:
            denied.update(active[-4:])
        if r.end:
            active.clear()
    return denied


def direction():
    # Gap, nonordinary, bad quality, plain, start, end, both.
    cases = extras = 0
    for n in (4, 5):
        orders = list(permutations(range(4))) if n == 4 else [range(5), range(4,-1,-1)]
        for flags in product(range(7), repeat=n):
            seq = [(Row(0, i+1, "other" if x == 1 else "P1", x in (4,6), x in (5,6), 0),
                    x != 2) for i, x in enumerate(flags)]
            got = guard.windows([r for i, (r, _) in enumerate(seq) if flags[i]])
            for order in orders:
                expected = reference([seq[i] for i in order if flags[i]])
                assert got >= expected
                extras += got != expected
                cases += 1
            relaxed = reference([(r, True) for i, (r, _) in enumerate(seq) if flags[i]])
            assert got == relaxed
    both = [Row(w, i, "P0", i == 1+w, i == 4+w, 0) for w in (0,1) for i in range(1,6)]
    assert guard.windows(both) == {1,2,3,4,5}
    for bad in (both + both[:1], [replace(both[0], start=None)], [replace(both[0], number=None)]):
        try:
            guard.windows(bad)
        except ValueError:
            continue
        raise AssertionError("ambiguous input")
    return cases, extras


A, B, C, D = "mock-Ar", "mock-Av", "mock-Br", "mock-Cr"
SCOPE = ((A, "mock-A", "train", 1), (B, "mock-A", "train", 1),
         (C, "mock-B", "validation", 2), (D, "mock-C", "train", 3))
SCHEMA = """CREATE TABLE loci (source_id TEXT, locus_id TEXT, transcriber TEXT NOT NULL,
    page TEXT, folio_group TEXT, split TEXT, alphabet TEXT, locus_type TEXT, eligible INTEGER,
    record_json TEXT, PRIMARY KEY (source_id, locus_id, transcriber))"""
INSERT = "INSERT INTO loci VALUES (?,?,?,?,?,?,?,?,?,?)"


def fixtures(change=0, noise="unused"):
    # 1..7 move a single historical predicate hit from the dummy face to a vital row.
    def key(i):
        return (A+".02" if change == i else D+"."+str(i))
    def entry(i):
        return [noise, noise, [key(i), 9], noise]
    a = key(1)
    records = [
        {"lines": {a.split(".")[0]+"/"+a: {"raw": {"opaque": noise}},
                   A+"/"+A+".02": {"raw": "ineligible"}} if change != 1 else
                  {A+"/"+a: {"raw": {"opaque": noise}}}, "views": noise},
        {v: {"training": [entry(i)], "panel": [entry(i+1)]}
         for v, i in (("literal", 2), ("STA", 4))},
        {"addresses": [[noise, key(6), noise]]*2},
        {"strata": {"unused": {"locations": [[noise, noise, key(7)]]}}},
        {D: {"windows": [{"line": 8, "later_lines": 2, "three": True, "evidence": "top",
                          "sham_proxy": 12, "opaque": noise}]}}
    ]
    packets = tuple(json.dumps(r).encode() for r in records)
    # Three sides x 6 rows and one x 15. C loses its second paragraph in ZL.
    seal = guard.Seal(SCOPE, frozenset({(A,1), (A,3), (C,1)}), tuple(map(guard.blob, packets)),
                      (1,1,1,1,1,2,1), (33,33), (18,15), ((1,4,1,1,7),)*2, 1)
    return packets, seal


def mock_db(noise="unused", modifier=None):
    db = sqlite3.connect(":memory:", cached_statements=0)
    db.execute(SCHEMA)
    for p, g, split, _ in SCOPE:
        for w in guard.VIEWS:
            for i in range(1, 16 if p == D else 7):
                ok = p != D and not (p == C and w == "ZL" and i >= 4)
                key = p + (".02" if p == A and i == 2 else "."+str(i))
                rec = dict(locus_number=i, paragraph_start=i%3==1, paragraph_end=i%3==0,
                           line_analysis_eligible=ok, ignored=noise)
                db.execute(INSERT, (w,key,"",p,g,split,noise,"P0",int(ok),json.dumps(rec)))
    # Invalid JSON is fatal on projection. Decoys include a prefix trap, a wrong
    # source, and correct prefix with the wrong page/group/split respectively.
    for j, (w, key, p, g, split) in enumerate((
        ("IT","mock-reservedr.1","mock-reservedr","mock-reserved","test"),
        ("IT","mock-transfer.1","mock-transfer","mock-transfer","validation"),
        ("ZL",A+"2.1",A+"2","mock-A","train"), ("other",A+".1",A,"mock-A","train"),
        ("IT",A+".40",B,"mock-A","train"), ("IT",A+".41",A,"mock-B","train"),
        ("IT",A+".42",A,"mock-A","test"))):
        db.execute(INSERT,(w,key,str(j),p,g,split,noise,"P0",1,"!SENTINEL"))
    if modifier:
        modifier(db)
    db.commit()
    return db


def check(packets, seal, modifier=None, noise="unused"):
    db = mock_db(noise, modifier)
    out = StringIO()
    with redirect_stdout(out), redirect_stderr(out):
        result = guard.run(db, packets, seal)
    assert out.getvalue() == ""
    return result


def expect(it, zl):
    return {w: dict(eligible=c, physical=c) for w, c in zip(guard.VIEWS,(it,zl))}


def checks():
    packets, seal = fixtures()
    expected = expect((3,2), (2,1))
    assert check(packets, seal) == expected
    # Unrequested payload fields may change in freshly signed mock inputs.
    assert check(*fixtures(noise="SENTINEL"), noise="SENTINEL") == expected
    for i in range(1,8):
        assert check(*fixtures(i)) == expect((2,2), (1,1))
    # Numeric aliases may never stand in for an exact text match.
    bad = list(packets)
    bad[2] = bad[2].replace(b"mock-Cr.6", b"mock-Ar.2")
    def resign(values):
        return replace(seal, pins=tuple(map(guard.blob, values)))
    assert check(tuple(bad), resign(bad)) is None
    # Cover an endpoint on B with the opening or sham. Sites on the denied
    # first row of A still carry the paragraph start.
    for start, sham, later in ((1, None, 1), (4, 1, 1)):
        changed = list(packets)
        changed[-1] = json.dumps({B: {"windows": [
            dict(line=start, sham_proxy=sham, later_lines=later, three=True, evidence="red")
        ]}}).encode()
        hits = ((1,4,1,1,3 if sham is None else 6),)*2
        assert check(tuple(changed), replace(resign(changed), hits=hits)) == expect((2,2), (1,1))
    for j in range(5):
        broken = list(packets)
        broken[j] = b"{"
        assert check(tuple(broken), seal) is None
        assert check(tuple(broken), resign(broken)) is None
    for item in (replace(seal, scope=SCOPE+SCOPE[:1]), replace(seal, scope=SCOPE[:-1]),
                 replace(seal, scope=SCOPE+((A, "mock-A", "test", 1),)),
                 replace(seal, scope=(("real", "g", "train", 1),)),
                 replace(seal, scope=SCOPE[:1]+((B,"mock-A","validation",1),)+SCOPE[2:]),
                 replace(seal, sizes=(1,1,1,1,0,2,1)), replace(seal, starts=2),
                 replace(seal, strict=(18,16)), replace(seal, hits=((1,4,1,1,6),)*2),
                 replace(seal, prior=frozenset({("outside",1)}))):
        assert check(packets, item) is None
    where = " WHERE source_id='ZL' AND page='mock-Cr' AND locus_id='mock-Cr.15'"
    for sql in ("DELETE FROM loci"+where, "UPDATE loci SET eligible=1"+where,
                "UPDATE loci SET record_json='!SENTINEL'"+where,
                "UPDATE loci SET record_json=json_remove(record_json,'$.paragraph_end')"+where,
                "UPDATE loci SET record_json=json_set(record_json,'$.paragraph_start',1)"+where,
                "UPDATE loci SET locus_id='mock-Cr.25'"+where,
                "INSERT INTO loci SELECT source_id,locus_id,'2',page,folio_group,split,alphabet,"
                "locus_type,eligible,record_json FROM loci"+where):
        assert check(packets, seal, lambda db: db.execute(sql)) is None
    # On B both sources can supply rows 1,2 and 5,6 in two paragraphs.
    # Rows 3 and 4 have mismatched flags in both fixtures. Only the second
    # fixture has a four-line window, and then only in IT, denying both views.
    def split(db, spanning):
        for w in guard.VIEWS:
            for i in (3, 4, 5):
                start = i == 5 or (i == 4 and w == ("ZL" if spanning else "IT"))
                end = i == 3 and w == "ZL"
                db.execute("""UPDATE loci SET record_json=json_set(record_json,
                    '$.paragraph_start',json(?),'$.paragraph_end',json(?))
                    WHERE source_id=? AND page=? AND locus_id=?""",
                    (json.dumps(start), json.dumps(end), w, B, B+"."+str(i)))
    assert check(packets, seal, lambda db: split(db, False)) == expected
    assert check(packets, seal, lambda db: split(db, True)) == expect((2,2), (1,1))
    # Compare the reducer to backwards + explicit cross-line role pairs,
    # for every possible extra removal on B.
    for bits in product((False,True), repeat=6):
        deny = frozenset(i+1 for i, b in enumerate(bits) if b)
        rows = [Row(v, i, "P0", i%3==1, i%3==0, 3) for v in (0,1) for i in range(1,7)]
        blocks = backwards(rows, deny)[0]
        ok = (any(len(block) >= 2 for block in blocks.values()) and
              any(p != q and a[1] == b[1] for p in blocks for q in blocks
                  for a in blocks[p] for b in blocks[q]))
        s = replace(seal, prior=seal.prior | {(B, i) for i in deny})
        assert check(packets, s) == (expected if ok else expect((2,2), (1,1)))
    db = sqlite3.connect(":memory:")
    db.execute(SCHEMA)
    db.set_authorizer(guard.permit)
    for sql in ("SELECT alphabet FROM loci", "SELECT transcriber FROM loci",
                "SELECT length(record_json) FROM loci", "DELETE FROM loci"):
        try:
            db.execute(sql)
        except sqlite3.DatabaseError:
            continue
        raise AssertionError("unexpected column or operation")
    db.close()


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 1:
        raise SystemExit(2)
    cases, extras = direction()
    checks()
    print("OK", cases, "invented orders,", extras, "strict supersets, 64 veto sets and fault checks")
