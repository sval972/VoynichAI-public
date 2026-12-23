"""Append-only stage transport. Each process receives only its authorized files."""
from hashlib import sha256
from pathlib import Path
import json
import os
import time

import core
import reader


def pack(data):
    return json.dumps(data,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def digest(b):
    return sha256(b).hexdigest()


def save(path,obj):
    raw=pack(obj)
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    assert path.read_bytes()==raw
    return digest(raw)


def read(path,pin):
    raw=path.read_bytes()
    assert digest(raw)==pin
    return json.loads(raw)


def inputs(offers):
    separated={}
    for tag,offer in offers.items():
        blocks=offer["blocks"]
        assert list(map(len,blocks))==[480,144,144]
        assert all(type(x)==int and 0<=x<26 for part in blocks for x in part)
        assert sorted(offer["menu"]) in (["F"],["F","L"])
        separated[tag]=[dict(prefix=blocks[0]),dict(first=blocks[1],menu=offer["menu"]),dict(raw=blocks[2])]
    return {label:{tag:records[i] for tag,records in separated.items()}
            for i,label in enumerate(("prefix","first","raw"))}


def isolate(folder,offers,gold):
    assert set(offers)==set(gold) and len(gold)==72
    return {name:save(folder/(name+".json"),obj) for name,obj in {**inputs(offers),"gold":gold}.items()}


def fit_case(prefix,layout,refs):
    return {v:reader.fit(prefix,layout[v][0],refs) for v in reader.VIEWS}


def admit_case(first,menu,layout,locked,refs):
    return {v:reader.admit(first,menu,layout[v][1],locked[v],refs) for v in reader.VIEWS}


def check_batch(root,checkpoint,record,replay):
    path=root/(checkpoint+".json")
    if replay:
        assert path.read_bytes()==pack(record)
    else:
        save(path,record)


def forecast_case(root,prefix,raw,layout,locked,admissions,refs,replay=False):
    parts={v:reader.lines(raw,v) for v in reader.VIEWS}
    pairs=reader.controller(parts)
    assert len(pairs)<=115
    initial={}
    rows={}
    for v in reader.VIEWS:
        call=admissions[v]["call"]
        initial[v]=reader.baseline(prefix,layout[v][0],parts[v],locked[v],call,refs)
        check_batch(root,v,initial[v],replay)
        rows[v]=[]
        if call:
            for start in range(0,len(pairs),8):
                batch=reader.batch(pairs[start:start+8],parts[v],locked[v],call,refs)
                check_batch(root,v+str(start),batch,replay)
                rows[v].extend(batch)
    high={v:{m:b["best"] for m,b in lock["banks"].items()} for v,lock in locked.items()}
    return dict(pairs=pairs,admissions=admissions,high=high,baselines=initial,rows=rows,
                decision=reader.decide(admissions,initial,pairs,rows))


def execute(stage,folder,previous,layout,reference,monitor):
    import audit
    geometry=reader.geometry(layout)
    refs=core.references(reference,geometry["IT"][1])
    assert set(refs)=={"L","F"}
    links=previous["artifacts"].copy()
    def fetch(name):
        return read(folder/(name+".json"),links[name])
    def seal(name,obj):
        assert name not in links
        links[name]=save(folder/(name+".json"),obj)
    pre=fetch("prefix")
    tags=sorted(pre)
    assert len(tags)==72
    if stage=="fit":
        for tag in tags:
            seal(tag+"fit",fit_case(pre[tag]["prefix"],geometry,refs))
            monitor.check()
        assert sum(p.stat().st_size for p in folder.glob("*fit.json"))<=32*1024**2
        return links
    first=fetch("first")
    assert set(first)==set(pre)
    if stage=="admit":
        for tag in tags:
            locked=fetch(tag+"fit")
            seal(tag+"adm",admit_case(**first[tag],layout=geometry,locked=locked,refs=refs))
            monitor.check()
        return links
    raw=fetch("raw")
    assert set(raw)==set(pre)
    replay=stage=="audit"
    assert replay or stage=="forecast"
    records={}
    offers={}
    for tag in tags:
        monitor.begin_case()
        locked=fetch(tag+"fit")
        adm=fetch(tag+"adm")
        prefix=pre[tag]["prefix"]
        if replay:
            assert fit_case(prefix,geometry,refs)==locked
            assert admit_case(**first[tag],layout=geometry,locked=locked,refs=refs)==adm
        local=folder/tag
        if not replay:
            local.mkdir()
        result=forecast_case(local,prefix,raw[tag]["raw"],geometry,locked,adm,refs,replay)
        if not replay:
            seal(tag+"record",result)
        else:
            sealed=fetch(tag+"record")
            assert pack(result)==pack(sealed)
            audit.audit_decision(dict(blocks=[prefix,first[tag]["first"],raw[tag]["raw"]],
                                      menu=first[tag]["menu"]),sealed)
            records[tag]=sealed
            offers[tag]=dict(blocks=[prefix,first[tag]["first"],raw[tag]["raw"]],menu=first[tag]["menu"])
        assert sum(p.stat().st_size for p in local.iterdir())+(folder/(tag+"record.json")).stat().st_size<=3*1024**2
        monitor.end_case()
    if replay:
        # No join until all 72 records match and all 72 observable decisions have been checked.
        return audit.grade(offers,records,fetch("gold"))
    return links

