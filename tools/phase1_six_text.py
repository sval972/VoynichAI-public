"""Frozen discovery vocabulary. Predict on 44-word text alone before joining picture custody."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from tools.phase1_gerard_text_source import project
from tools.phase1_six_plants import HOME,PAIR,keep

# Noun and cues must occur within a single span of at most nine surviving words.
# Discovery pages 38,1006,1558. No historical outcome, size or plant identity is a cue.
RULES={
    "leaf":{
        "narrow undivided blades":({"leaues","leafe"},{"narrow"}),
        "lobed or divided":({"leaues","leafe"},{"carued","iagged"}),
    },
    "root":{
        "lateral creeping axis":({"root","roots"},{"creeping"}),
        "one dominant axis":({"root","roots"},{"chiefe"}),
    },
    "flower":{
        "clustered terminal heads":({"floures","floure"},{"tuft"},{"top"}),
    },
    "habit":{
        "upright stem":({"stalke","stalkes"},{"high"}),
        "hanging from support":({"hanging"},{"barkes","bodies","trees"}),
    },
}


def call(words):
    windows=[set(words[i:i+9]) for i in range(len(words))]
    result={}
    for field,options in RULES.items():
        possible=[v for v,groups in options.items() if
                  any(all(w.intersection(required) for required in groups) for w in windows)]
        result[field]=possible[0] if len(possible)==1 else None
    return result


def run():
    selected=json.loads((HOME/"selection.json").read_bytes())
    entries=[r for p in selected["pairs"] for r in p["entries"]]
    assert len(entries)==12
    docs,denied=project({r["printed"] for r in entries})
    raw=(PAIR/"opaque_passages.json").read_bytes()
    assert sha256(raw).hexdigest()=="9ba5b633ad9757ce652c74f0309670161fffdb0b452097de85b3fccb64501fb2"
    allowed={r[k] for r in entries for k in ("desc","remedy")}
    # Custody restricts by handle before issuing any token array.
    offers={k:v for k,v in json.loads(raw).items() if k in allowed}
    assert len(offers)==24
    types={}; inverse={}; texts={}
    for r in entries:
        for k,body in zip(("desc","remedy"),docs[r["printed"]],strict=True):
            clear=[w for w in body if w not in denied][:44]
            opaque=offers[r[k]]
            assert len(opaque)==len(clear)==44
            for w,h in zip(clear,opaque):
                assert types.setdefault(w,h)==h and inverse.setdefault(h,w)==w
            texts[r[k]]=clear
    # Only text arrays and anonymous offer handles enter call(); no grade, art, role or source address.
    answers={h:call(texts[h]) for h in sorted(texts)}
    data=(json.dumps(answers,sort_keys=True,indent=2)+"\n").encode()
    keep(HOME/"text_calls.json",data)
    pin=sha256(data).hexdigest()
    rows=[]
    for pair in selected["pairs"]:
        a,b=pair["entries"]
        incompatible=[k for k in RULES if answers[a["desc"]][k] and answers[b["desc"]][k]
                      and answers[a["desc"]][k]!=answers[b["desc"]][k]]
        same=0;calls=0;remedy_only=0
        for r in (a,b):
            for k,p in answers[r["desc"]].items():
                q=answers[r["remedy"]][k]
                same+=int(p is not None and p==q); calls+=int(p is not None)
                remedy_only+=int(p is None and q is not None)
        rows.append(dict(scans=[a["leaf"],b["leaf"]],incompatible=incompatible,
                         description_calls=calls,same_remedy_calls=same,remedy_only=remedy_only))
    out=dict(calls_sha256=pin,pairs=rows,discriminating=sum(bool(r["incompatible"]) for r in rows),
             assessed_fields=96,absent_grade="No rule infers visual absence.")
    keep(HOME/"text_decision.json",(json.dumps(out,sort_keys=True,indent=2)+"\n").encode())
    print(json.dumps(out))


if __name__=="__main__":
    assert call("leaues narrow and iagged".split())["leaf"] is None
    assert call("root creeping".split())["root"]=="lateral creeping axis"
    assert call(["floures","top"]+["a"]*9+["tuft"])["flower"] is None
    if sys.argv[1:]==["score"]:run()
    elif sys.argv[1:]==["fixtures"]:print("Opposing, positive and displaced cues passed.")
    else:raise ValueError("Choose fixtures or score.")
