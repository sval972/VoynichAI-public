"""Pure stage functions. The reader receives only its phase-specific JSON input."""
import json
import sys
from .core import ALPHABET, Passage, pattern, keyfit
from .reader import free_prefix, fixed_prefix, acceptance
from .decision import grade_trial, adjudicate


def parse_catalog(rows):
    return [Passage(witness,work+"/"+address,words) for work,witness,address,words in rows]


def predict(catalog, offers, keys):
    result={}
    cache={}
    for b,group in offers.items():
        result[b]={}
        for oid,q in group.items():
            if set(q)!={"prefix","future_slots"}:
                raise ValueError("Unscheduled reader field")
            pref,k=q["prefix"],q["future_slots"]
            if keys is not None:
                row=fixed_prefix(catalog,pref,keys[b],k)
            else:
                canon="".join(ALPHABET[j] for j in pattern(pref))
                tag=canon,k
                if tag not in cache:
                    cache[tag]=free_prefix(catalog,canon,k)
                row=dict(cache[tag])
                if canon:
                    trans=dict(zip(pref,canon))
                    new=next(c for c in ALPHABET if c not in canon)
                    row["possible_rows"]={s:row["possible_rows"][trans.get(s,new)] for s in ALPHABET}
            result[b][oid]=row
    return result


def declare(rows,future):
    if rows.keys()!=future.keys() or any(rows[b].keys()!=future[b].keys() for b in rows):
        raise ValueError("Missing or extra offers")
    return {b:{oid:acceptance(r,future[b][oid]) for oid,r in g.items()} for b,g in rows.items()}


def run(phase, data):
    expected={"fit":{"train","tables"},"predict":{"prefix","catalog","keys"},
              "declare":{"predictions","future"}}[phase]
    if set(data)!=expected:
        raise ValueError("Unexpected data at "+phase)
    if phase=="fit":
        return {b:keyfit(rows,data["tables"]) for b,rows in data["train"].items()}
    if phase=="predict":
        return predict(parse_catalog(data["catalog"]),data["prefix"],data["keys"])
    return declare(data["predictions"],data["future"])


def no_external_input(event,args):
    if event=="open" or event.startswith(("os.","subprocess.","socket.","ctypes.","winreg.")):
        raise PermissionError("Reader has only its supplied inputs")


if __name__=="__main__":
    sys.addaudithook(no_external_input)
    message=json.load(sys.stdin)
    json.dump(run(message["phase"],message["data"]),sys.stdout,sort_keys=True,separators=(",",":"))
