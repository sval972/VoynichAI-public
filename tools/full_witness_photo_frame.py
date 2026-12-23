"""Recover only the released FULL witness rosters. No images, scores or draw."""
from collections import defaultdict
from hashlib import sha256
from math import comb
from pathlib import Path
import json
import re
import sqlite3

from tools.f49_tally import DATABASE, MANIFEST, ROOT
from tools.second_sign_opportunity import valid_words, mask
from tools.carrier_root_target_audit import segment

LEAVES = "f4 f7 f13 f17 f19 f21 f25 f30 f37 f44 f45 f47 f49 f51 f52".split()
ARCHIVE = ROOT / "results/E2373/r02/target.json"
DIGEST = "e29f2cae6fbe4ab753bc524ce9e891d3adf68f6104c610bef4a0084bc2bf1e46"
DEST = ROOT / "results/preparation/full_witness_photo_frame.json"


def enrolled(conn, manifest):
    by_word = defaultdict(list)
    for g in LEAVES:
        assert manifest[g]["split"] == "validation"
        lines = defaultdict(dict)
        for page, source, raw in conn.execute(
            "SELECT page,source_id,record_json FROM loci WHERE folio_group=? AND split='validation' "
            "AND locus_type='P0' AND source_id IN ('IT','ZL')", (g,)
        ):
            assert page in manifest[g]["pages"]
            row = json.loads(raw)
            words = valid_words(row)
            if words:
                readings = lines[page, int(row["locus_number"])]
                assert source not in readings
                readings[source] = words
        for (page, line), rows in lines.items():
            if set(rows) != {"IT","ZL"} or len(rows["IT"]) != len(rows["ZL"]):
                continue
            for rank, (left,right) in enumerate(zip(rows["IT"],rows["ZL"]), 1):
                if left == right and mask(left):
                    by_word[left].append(f"{page}/P0/{line}/{rank}")
    return by_word


def audit_locations(db, manifest):
    # Pair in SQL. Independently apply the archived filters, order and tokenizer.
    inventory = defaultdict(set)
    for g in LEAVES:
        assert manifest[g]["split"] == "validation"
        sql = """SELECT a.page, a.record_json, b.record_json FROM loci a JOIN loci b
                 ON a.folio_group=b.folio_group AND a.page=b.page AND a.split=b.split
                 AND a.locus_type=b.locus_type AND json_extract(a.record_json,'$.locus_number')
                    =json_extract(b.record_json,'$.locus_number')
                 WHERE a.source_id='IT' AND b.source_id='ZL' AND a.folio_group=?
                   AND a.split='validation' AND a.locus_type='P0'"""
        for page, left, right in db.execute(sql, (g,)):
            assert page in manifest[g]["pages"]
            a,b = json.loads(left), json.loads(right)
            def admissible(r):
                return (r["effective_variables"].get("I") == "H"
                        and r["effective_variables"].get("H") == "1" and not r["invalid_locus"]
                        and "uncertain" not in r["boundaries"] and len(r["segments"]) >= 4
                        and not {"linked_fragment","drawing_interruption","truncated"}.intersection(
                            r["flags"] + r["line_analysis_exclusions"]))
            if not (admissible(a) and admissible(b)) or len(a["segments"]) != len(b["segments"]):
                continue
            for i,w in enumerate(a["segments"]):
                if w == b["segments"][i] and re.fullmatch("[a-z]+",w) and len(segment(w,True)) >= 2:
                    inventory[w].add("/".join((page,"P0",str(int(b["locus_number"])),str(i+1))))
    return inventory


def pick(loc):
    return sha256(("full-witness-photo/v1/" + loc).encode("ascii")).digest(),loc


def build():
    payload = ARCHIVE.read_bytes()
    assert sha256(payload).hexdigest() == DIGEST
    panels = json.loads(payload)["panels"]
    manifest = json.loads(MANIFEST.read_bytes())
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        locations = enrolled(db,manifest)
        second = audit_locations(db,manifest)
    assert len(locations) == 448 and sum(map(len,locations.values())) == 836
    assert {w:set(v) for w,v in locations.items()} == second
    frame = {}
    for rep, n in (("compound",230),("literal",251)):
        roster = panels["full/"+rep]["witness"]
        words = ["".join(units) for units in roster]
        assert len(words) == len(set(words)) == n
        occupied = set()
        record = []
        for units,w in zip(roster,words):
            assert segment(w,rep=="compound") == tuple(units)
            opts = {tuple(units[:i]) for i in range(max(0,len(units)-2),len(units)+1)}
            assert not opts.intersection(occupied)
            occupied.update(opts)
            loc = min(locations[w],key=pick)
            reverse_order = sorted((sha256(b"full-witness-photo/v1/"+v.encode()).hexdigest(),v) for v in second[w])
            assert loc == reverse_order[0][1]
            record.append(dict(units=units,at=loc,occurrences=sorted(locations[w])))
        frame[rep] = record
    return frame


def lower(N,n,uncorroborated):
    successes = n - uncorroborated
    for K in range(N+1):
        ways = sum(comb(K,x)*comb(N-K,n-x) for x in range(successes,min(n,K)+1) if n-x <= N-K)
        if 40*ways > comb(N,n):
            return K


if __name__ == "__main__":
    contents = (json.dumps(build(),ensure_ascii=True,sort_keys=True,separators=(",",":"))+"\n").encode()
    if DEST.exists() and DEST.read_bytes() != contents:
        raise ValueError("Archived roster changed")
    DEST.write_bytes(contents)
    print("Full frame",sha256(contents).hexdigest(), "compound 230, raw 251")
    for N,n in ((230,41),(251,28)):
        vals = [lower(N,n,e) for e in range(4)]
        # Independent inversion over the number of failures in the population.
        for e,expected in enumerate(vals):
            feasible = [F for F in range(N+1) if 40*sum(
                comb(F,j)*comb(N-F,n-j) for j in range(min(F,e)+1) if n-j <= N-F
            ) > comb(N,n)]
            assert N-max(feasible) == expected
        print(N,n,vals)
