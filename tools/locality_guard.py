"""Private in-memory prototype. Only fictitious scopes. No launcher, paths or external sinks."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha1
import sqlite3

from locality_layout_inventions import Row, agreed, index, possible, require

VIEWS = ("IT", "ZL")


def windows(rows):
    # Union by side across both readings. A gap is real only on a complete input.
    table = index(rows, frozenset(), True)
    blocked = set()
    for w in range(2):
        for i in table:
            seq = [table.get(j, {}).get(w) for j in range(i, i + 4)]
            if (all(r and r.kind != "other" for r in seq)
                    and not any(r.start for r in seq[1:])
                    and not any(r.end for r in seq[:-1])):
                blocked.update(range(i, i + 4))
    return frozenset(blocked)


@dataclass(frozen=True)
class Seal:
    # Trusted, independently bound fixture inputs, never supplied by the rows.
    scope: tuple  # (side, physical group, split, sheet)
    prior: frozenset  # additional fixed (side, numeric row) denials
    pins: tuple
    sizes: tuple  # selected records per mask, splitting E2402 by view and allocation
    ordinary: tuple
    strict: tuple
    hits: tuple  # per witness, including opening blocks and shams
    starts: int


def blob(data):
    require(type(data) is bytes and 0 < len(data) <= 32 * 1024 * 1024)
    return sha1(b"blob %d\0" % len(data) + data).hexdigest()


def number(page, key):
    require(type(key) is str and key.startswith(page + "."))
    s = key[len(page)+1:]
    require(s.isascii() and s.isdigit() and 0 < int(s) <= 100000)
    return int(s)


def validate(scope):
    # Intentionally impossible for a real manuscript manifest. No implicit default.
    pages = {}
    groups = {}
    for p, g, split, sheet in scope:
        require(type(p) is str and type(g) is str and g.startswith("mock-")
                and p in (g+"r", g+"v") and "." not in p and p.isascii()
                and p not in pages and split in ("train", "validation")
                and type(sheet) is int and sheet > 0)
        require(groups.setdefault(g, (split, sheet)) == (split, sheet))
        pages[p] = (g, split, sheet)
    require(pages)
    return pages


# No other field of any mask is supplied to the Python reducer.
SELECTORS = (
    """SELECT key FROM json_each(?,'$.lines') WHERE json_type(value,'$.raw')='object'""",
    *(f"""SELECT json_extract(value,'$[2][0]') FROM json_each(?,'$.{v}.{s}')"""
      for v in ("literal", "STA") for s in ("training", "panel")),
    """SELECT json_extract(value,'$[1]') FROM json_each(?,'$.addresses')""",
    """SELECT json_extract(x.value,'$[2]') FROM json_each(?,'$.strata') v,
       json_each(v.value,'$.locations') x""",
)
OPENINGS = """
SELECT p.key, json_extract(w.value,'$.line'),json_extract(w.value,'$.later_lines'),
       json_extract(w.value,'$.sham_proxy'),json_type(w.value,'$.sham_proxy')
FROM json_each(?) p,json_each(p.value,'$.windows') w
WHERE json_type(w.value,'$.three')='true'
  AND json_extract(w.value,'$.evidence') IN ('red','gap','top')"""


def masks(pages, packets, seal):
    require(type(packets) is tuple and len(packets) == 5)
    require(tuple(map(blob, packets)) == seal.pins)
    spacing, allocation, dispute, copy, geom = (r.decode("utf-8-sig") for r in packets)
    inputs = (spacing, allocation, allocation, allocation, allocation, dispute, copy)
    keys = [set() for _ in range(4)]
    blocks = set()
    engine = sqlite3.connect(":memory:")
    try:
        engine.execute("PRAGMA temp_store=MEMORY")
        engine.execute("PRAGMA query_only=ON")
        # The historical wildcard loops must equal these four explicit bags.
        require(sorted(engine.execute("""SELECT v.key,x.key,x.type FROM json_each(?) v,
                    json_each(v.value) x""", (allocation,))) ==
                sorted((v, s, "array") for v in ("literal", "STA") for s in ("training", "panel")))
        for j, (sql, text, count) in enumerate(zip(SELECTORS, inputs, seal.sizes, strict=True)):
            n = 0
            for (value,) in engine.execute(sql, (text,)):
                require(type(value) is str)
                if j == 0:
                    side, key = value.split("/")
                    require(side == key.partition(".")[0])
                else:
                    key = value
                    side = key.partition(".")[0]
                require(side in pages)
                number(side, key)
                keys[(0, 1, 1, 1, 1, 2, 3)[j]].add(key)
                n += 1
            require(n == count)
        require(len(keys[0]) == seal.sizes[0])
        used = set()
        for p, i, later, sham, kind in engine.execute(OPENINGS, (geom,)):
            require(p in pages and type(i) is type(later) is int
                    and 0 < i <= 100000 and 1 <= later <= 100000 and (p, i) not in used)
            used.add((p, i))
            blocks.update((p, j) for j in range(i, i + 2 + later))
            require(kind in ("null", "integer"))
            if sham is not None:
                require(type(sham) is int and 0 < sham <= 100000)
                blocks.update((p, j) for j in range(sham, sham + 3))
        require(len(used) == seal.starts)
    finally:
        engine.close()
    return keys, blocks


# Exact prefix interval under the builder's ASCII locus grammar. No full JSON leaves SQL.
READ = """SELECT locus_id,locus_type,eligible,
    CASE WHEN json_type(record_json,'$.locus_number')='integer'
         THEN json_extract(record_json,'$.locus_number') END,
    json_type(record_json,'$.paragraph_start'),json_type(record_json,'$.paragraph_end'),
    json_type(record_json,'$.line_analysis_eligible')
    FROM main.loci INDEXED BY sqlite_autoindex_loci_1
    WHERE source_id=? AND locus_id>=? COLLATE BINARY AND locus_id<? COLLATE BINARY
    AND page=? AND folio_group=? AND split=?"""
COLUMNS = {"locus_id", "locus_type", "eligible", "record_json",
           "source_id", "page", "folio_group", "split"}


def permit(op, a, b, schema, origin):
    allowed = (origin is None and (
        op == sqlite3.SQLITE_SELECT or
        (op == sqlite3.SQLITE_READ and schema == "main" and a == "loci" and b in COLUMNS) or
        (op == sqlite3.SQLITE_FUNCTION and b in ("json_type", "json_extract"))))
    return sqlite3.SQLITE_OK if allowed else sqlite3.SQLITE_DENY


def reduce_private(db, packets, seal):
    pages = validate(seal.scope)
    require(type(seal.prior) is frozenset and all(
        p in pages and type(i) is int and i > 0 for p, i in seal.prior))
    keys, blocks = masks(pages, packets, seal)
    fixed = blocks | seal.prior
    for bank in keys:
        for key in bank:
            p = key.partition(".")[0]
            fixed.add((p, number(p, key)))
    db.set_authorizer(permit)
    ordinary, strict = Counter(), Counter()
    hits = [[0]*5 for _ in VIEWS]
    unchecked = set.union(*keys)
    out = {(w, k): [0, set()] for w in VIEWS for k in ("eligible", "physical")}
    for p, (g, split, sheet) in pages.items():
        rows = []
        for v, w in enumerate(VIEWS):
            args = (w, p+".", p+"/", p, g, split)
            plan = list(db.execute("EXPLAIN QUERY PLAN " + READ, args))
            require(len(plan) == 1 and plan[0][-1] ==
                    "SEARCH main.loci USING INDEX sqlite_autoindex_loci_1 (source_id=? AND locus_id>? AND locus_id<?)")
            for key, t, ok, i, start, end, eligible in db.execute(READ, args):
                require(type(i) is int and number(p, key) == i)
                require(type(t) is str and len(t) == 2 and "A" <= t[0] <= "Z"
                        and t[1] in "abcdefghijklmnopqrstuvwxyz0123456789")
                require(type(ok) is int and ok in (0, 1)
                        and all(x in ("true", "false") for x in (start, end, eligible))
                        and ok == (eligible == "true"))
                normal = t in ("P0", "P1")
                require(normal or not ok)
                rows.append(Row(v, i, t if normal else "other", start == "true", end == "true", 3*ok))
                if normal:
                    ordinary[w] += 1
                    strict[w] += ok
                    unchecked.discard(key)
                    for j, bank in enumerate(keys):
                        hits[v][j] += key in bank
                    hits[v][-1] += (p, i) in blocks
        denied = windows(rows) | frozenset(i for side, i in fixed if side == p)
        # No supplier veto deletes an original marker or creates adjacency.
        panels = agreed(rows, denied, complete=True)
        for (w, f), cell in out.items():
            if possible(panels[VIEWS.index(w)], f == "physical"):
                cell[0] += 1
                cell[1].add(sheet)
    require(not unchecked)
    require(tuple(map(tuple, hits)) == seal.hits)
    for counts, expected in ((ordinary, seal.ordinary), (strict, seal.strict)):
        require(tuple(counts[w] for w in VIEWS) == expected)
    require(all(out[w, "eligible"] == out[w, "physical"] for w in VIEWS))
    return {w: {f: (out[w, f][0], len(out[w, f][1])) for f in ("eligible", "physical")}
            for w in VIEWS}


def run(db, packets, seal):
    """Consume a dedicated disposable in-memory fixture. Entire release or None."""
    if type(db) is not sqlite3.Connection:
        return None
    try:
        try:
            require(type(seal) is Seal and not db.in_transaction)
            require(db.execute("PRAGMA database_list").fetchall() == [(0, "main", "")])
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA temp_store=MEMORY")
            db.execute("PRAGMA query_only=ON")
            db.execute("BEGIN")
            return reduce_private(db, packets, seal)
        finally:
            db.close()
    except BaseException:
        return None
