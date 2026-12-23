"""Score only explicitly frozen, exposed historical sensitivity inputs in the original estimator."""
import hashlib
import json
from collections import Counter
from pathlib import Path

from fullform_correspondence import align, assign, learn
from historical_word_grade import grade
from historical_word_interface import run
from seabor_calibration import write_once

DATA=Path("tmp/fit_overlap_20261130/inputs")
OUT=Path("results/feasibility/fit_overlap_20261130")
ORIGINAL=Path("tmp/fresh_words_20261130_custody")
CUTOFF=Path("results/feasibility/fresh_words_20261130/development_cutoffs.json")


def read(p): return json.loads(p.read_bytes())


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def geometry(parts):
    fit,held=parts["fit"],parts["held"]
    fs=Counter(s for w in fit.values() for s in w)
    hs=Counter(s for w in held.values() for s in w)
    lens=sorted(map(len,fit.values()))
    return {"fit_lengths":lens,"fit_sign_count":sum(lens),"fit_distinct":len(fs),
            "held_signs":sum(hs.values()),"held_distinct":len(hs),
            "held_signs_covered":sum(v for s,v in hs.items() if s in fs),
            "held_types_covered":len(hs.keys() & fs.keys())}


def invariants(before,after,roles):
    if before["query"]!=after["query"] or before["lists"].keys()!=after["lists"].keys():
        raise ValueError("Panel or list identity changed")
    for role,l in roles.items():
        old,new=before["lists"][l],after["lists"][l]
        if list(old["held"].items())!=list(new["held"].items()) or len(new["fit"])!=11:
            raise ValueError("Changed held list, presentation order or fit size")
        if role in ("foil1","foil2") and list(old["fit"].items())!=list(new["fit"].items()):
            raise ValueError("Changed unrelated foil fitting list")


def summarize(panel,key,scores):
    by_method=grade({panel:scores},{panel:key},read(CUTOFF))[panel]["methods"]
    report={}
    for m,result in by_method.items():
        genuine=result["offers"]["genuine"]
        rel=key["roles"]["relative"]
        absent=[h for h,row in key["answers"].items() if not row["relative"]]
        assert len(absent)==2
        selected=genuine["selected"]
        choices=scores[key["roles"][selected]][m]["choices"] if selected else {}
        forced=sum(choices.get(h) is not None for h in absent)
        report[m]={"end_to_end_on_two_true_absences":{"wrong":forced,"abstain":2-forced},"conditional":result["conditional"]["relative"],"genuine_decision":genuine["list"],
                   "selected_role":genuine["selected"],"end_to_end":genuine["words"],
                   "list_losses":{name:scores[key["roles"][name]][m]["loss"] for name in ("relative","foil1")},
                   "other_decisions":{n:v["list"] for n,v in result["offers"].items() if n!="genuine"}}
    return report


def fit_only_loss(query,candidate):
    # An input-only diagnostic on unpaired fitting words, with no held observations or grading key.
    a,b=list(query["fit"].values()),list(candidate["fit"].values())
    mapping=learn(a,b)
    total,_=assign([[align(w,z,mapping) for z in b] for w in a])
    return total/(len(a)*1_000_000)


def check_pair(high,low,role,query):
    for label,parts in high["lists"].items():
        if label!=role and list(parts["fit"].items())!=list(low["lists"][label]["fit"].items()):
            raise ValueError("A paired condition changed more than the relative fitting vocabulary")
    by_arm=[p["lists"][role]["fit"] for p in (high,low)]
    assert set(by_arm[0])!=set(by_arm[1])
    assert query==high["query"]==low["query"]
    return by_arm


def score_cases():
    original=read(ORIGINAL/"masked.json")
    key=read(ORIGINAL/"grade_key.json")
    published=read(Path("results/E2385/predictions.json"))
    manifest=read(OUT/"conditions.json")
    results={}
    expected={f"{prefix}_{level}" for prefix in ("a","b1","b2","b3") for level in ("high","low")}
    if set(manifest)!=expected: raise ValueError("Exactly four paired contrasts were frozen")
    for prefix in ("a","b1","b2","b3"):
        pair=[read(DATA/f"{prefix}_{level}.json") for level in ("high","low")]
        pid,=pair[0]
        p=[item[pid] for item in pair]
        rel=key[pid]["roles"]["relative"]
        w,z=check_pair(*p,rel,original[pid]["query"])
        if prefix=="a" and p[0]!=original[pid]:
            raise ValueError("Reference condition changed")
        if prefix!="a" and (len(w.keys() & z.keys())!=7 or sorted(map(len,w.values()))!=sorted(map(len,z.values()))):
            raise ValueError("Balanced controls lost common fillers or length matching")
    if set(manifest)!= {p.stem for p in DATA.glob("*.json")}:
        raise ValueError("The input files differ from the condition manifest")
    for name,condition in sorted(manifest.items()):
        f=DATA/(name+".json")
        if hashlib.sha256(f.read_bytes()).hexdigest()!=condition["sha256"]:
            raise ValueError("Input digest mismatch")
        payload=read(f)
        panel,=payload
        before,after=original[panel],payload[panel]
        roles=key[panel]["roles"]
        invariants(before,after,roles)
        scored=run(payload)
        if scored.returncode: raise RuntimeError(scored.stderr.decode())
        preds=json.loads(scored.stdout)[panel]
        for candidate,output in preds.items():
            if (before["lists"][candidate]==after["lists"][candidate] and
                    before["lists"][before["query"]]==after["lists"][after["query"]]):
                if output!=published[panel][candidate]:
                    raise ValueError("Unchanged input differs from its E2385 prediction")
        results[name]={"scores_sha256":fingerprint(preds),"input_sha256":condition["sha256"],
                       "geometry":{r:geometry(after["lists"][roles[r]]) for r in ("query","relative")},
                       "methods":summarize(panel,key[panel],preds),
                       "fit_only_loss":{r:fit_only_loss(after["lists"][roles["query"]],after["lists"][roles[r]])
                                        for r in ("relative","foil1")}}
    write_once(OUT/"results.json",results)


if __name__=="__main__":
    score_cases()
