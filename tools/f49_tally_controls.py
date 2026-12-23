"""Build synthetic controls from unordered boundary stocks. Never fetch ordered target counts."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from random import Random

from tools.f49_tally import OUT, WITNESSES, connect, interval, lengths, margins, plan
from tools.f49_tally_audit import audit, raw_band
from tools.f49_tally_score import score
from tools.f49_tally_preflight import preflight


def dump(path, value):
    encoded = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    if path.exists():
        if path.read_bytes() != encoded:
            raise ValueError("Existing record differs: " + path.name)
    else:
        path.write_bytes(encoded)


def commitment(db):
    result = {}
    for w in WITNESSES:
        args = (w, "f49", "f49v", "validation")
        where = " FROM loci WHERE source_id=? AND folio_group=? AND page=? AND split=?"
        number = "CAST(json_extract(record_json,'$.locus_number') AS INTEGER)"
        meta = db.execute("SELECT " + number + ",locus_type,json_extract(record_json,'$.paragraph_start')" +
                          where + " AND locus_type IN ('L0','P0') ORDER BY 1", args).fetchall()
        if [(k,t) for k,t,_ in meta] != [(k,"L0" if k%2 else "P0") for k in range(1,53)]:
            raise ValueError("Unexpected layout")
        if [k for k,t,p in meta if t=="P0" and p] != [2,28,36]:
            raise ValueError("Unexpected paragraphs")
        # The database returns only coordinates and digests; never return prose or ordered lengths.
        def ident(record):
            r = json.loads(record)
            return sha256(record.encode()).hexdigest()
        db.create_function("commit_record", 1, ident)
        digests = db.execute("SELECT " + number + ",commit_record(record_json)" + where +
                             " AND locus_type IN ('L0','P0') AND " + number + "<=41 ORDER BY 1",args).fetchall()
        result[w] = sha256(json.dumps(digests,separators=(",",":")).encode()).hexdigest()
        # Verify raw syntax and aggregate agreement with the imported parser without emitting any row outcome.
        def verified(record):
            r = json.loads(record)
            if raw_band(r["raw_source_lines"], r["locus_number"]) != interval(record):
                raise ValueError("Parser mismatch")
            return 1
        db.create_function("checked", 1, verified)
        count = db.execute("SELECT SUM(checked(record_json))" + where +
                           " AND locus_type='P0' AND "+number+"<=40", args).fetchone()[0]
        if count != 20:
            raise ValueError("Missing records")
    return result


def anonymize(labels):
    mapping = {}
    return [mapping.setdefault(v, chr(65 + len(mapping))) if v is not None else None for v in labels]


def controls():
    with connect() as db:
        tags = margins(db)
        bags = {w:lengths(db,w) for w in WITNESSES}
        pinned = dict(scoped_digest=commitment(db), source_checks=preflight(db))
    # Construction uses the published repeat series and aggregate stock only.
    layout = plan(tags, bags)
    if layout is None:
        raise ValueError("Unable to plant a joint solution")
    positive = {}
    for w in WITNESSES:
        candidates = defaultdict(list)
        for lo,hi in sorted(bags[w].elements()):
            candidates[hi].append(lo)
        positive[w] = [(candidates[hi].pop(0),hi) for hi in layout[w]]
        assert Counter(positive[w]) == bags[w]
    order = list(range(20))
    Random(2365).shuffle(order)
    negative = {w:[positive[w][i] for i in order] for w in WITNESSES}
    relaxed = {w:[(hi,hi) for _,hi in positive[w]] for w in WITNESSES}
    d = relaxed["ZL"][1][1]
    relaxed["ZL"][1] = (d,d+1)
    tags = anonymize(tags)
    split = {w:[(hi,hi) for _,hi in positive[w]] for w in WITNESSES}
    split["ZL"][1] = (d+1,d+1)
    fixtures = dict(positive=positive, wrong_order=negative, relaxed_only=relaxed, witness_split=split)
    decisions = {}
    for name, bands in fixtures.items():
        produced = score(tags,bands)
        if produced != audit(tags,bands):
            raise ValueError("Independent control solver disagreed")
        decisions[name] = produced
    OUT.mkdir(parents=True,exist_ok=True)
    dump(OUT/"commitments_r02.json",pinned)
    dump(OUT/"controls_r02.json",dict(tags=tags, bands=fixtures, decisions=decisions))
    print({k:(v["verdict"],v["rotation_hits"]) for k,v in decisions.items()})
    if [decisions[s]["verdict"] for s in fixtures] != ["support","clear_failure","inconclusive","inconclusive"]:
        raise ValueError("Registered controls failed")


if __name__ == "__main__":
    controls()
