"""E2388 inference stages. Read committed inputs and write immutable calls before the next disclosure."""
from hashlib import sha256
from pathlib import Path
import json

from tools.book_iv_challenge_custody import encoded
from tools.book_iv_challenge_reader import acceptance, fixed_prefix, free_prefix
from tools.book_iv_challenge_stages import OUT, committed_bytes, release, write_once
from tools.book_iv_source_pilot import ALPHABET, library, pattern
from tools.second_sign_calibration import keyfit


def load(name):
    return json.loads(committed_bytes(OUT/(name+".json")))


def infer(name):
    release()
    manifest=load("manifest")
    def phase(n):
        raw=committed_bytes(OUT/(n+".json"))
        if sha256(raw).hexdigest()!=manifest["hashes"][n]:
            raise ValueError("Wrong stage bytes at "+n)
        return json.loads(raw)
    if name=="fit":
        result={b:keyfit(rows) for b,rows in phase("train").items()}
    elif name=="declarations":
        future=phase("future")
        result={}
        for method in ("fitted_prefix","free_prefix","oracle_prefix"):
            predictions=load(method)
            result[method]={b:{o:acceptance(r, future[b][o]) for o,r in calls.items()}
                            for b,calls in predictions.items()}
    else:
        if name=="free_prefix":
            key=None
        elif name=="fitted_prefix":
            key=load("fit")
        elif name=="oracle_prefix":
            key=phase("oracle")
        else:
            raise ValueError("Unknown phase")
        catalog=[p for p in library() if p.witness not in ("LEV","DOUAI182")]
        result={}
        cache={}
        for b,offers in phase("prefix").items():
            result[b]={}
            for oid,offer in offers.items():
                pref,k=offer["prefix"],offer["future_slots"]
                if key is not None:
                    row=fixed_prefix(catalog,pref,key[b],k)
                else:
                    canon="".join(ALPHABET[j] for j in pattern(pref))
                    tag=canon,k
                    if tag not in cache:
                        cache[tag]=free_prefix(catalog,canon,k)
                    row=dict(cache[tag])
                    if canon:
                        # All symbols absent from the prefix are exchangeable.
                        trans=dict(zip(pref,canon))
                        new=next(c for c in ALPHABET if c not in canon)
                        row["possible_rows"]={s:row["possible_rows"][trans.get(s,new)] for s in ALPHABET}
                result[b][oid]=row
    write_once(OUT/(name+".json"),encoded(result))


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=["fit","fitted_prefix","free_prefix","oracle_prefix","declarations"])
    infer(p.parse_args().phase)
